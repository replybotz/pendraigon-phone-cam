# SPDX-License-Identifier: GPL-3.0-or-later
"""Compile-test ELF fallback and native SDL event dispatch without a phone."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]

STATIC_HARNESS=r'''
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
#include <unistd.h>
#include <string.h>
typedef struct {uint32_t type,reserved; uint64_t ts; uint32_t window,which,scan,key; uint16_t mod,raw; bool down,repeat;} Key;
typedef union {Key key; uint64_t align; unsigned char bytes[128];} Event;
static volatile bool initialized;
uint32_t SDL_WasInit(uint32_t flags) {return initialized ? flags : 0;}
uint64_t SDL_GetTicksNS(void) {return 1;}
int SDL_GetVersion(void) {return 3004000;}
bool SDL_PushEvent(Event *e) {printf("%u %u %u %u\n",e->key.type,e->key.key,e->key.mod,e->key.down); fflush(stdout); return true;}
int main(void) {initialized=true; puts("initialized"); fflush(stdout); usleep(700000); return 0;}
'''
DYNAMIC_HARNESS=r'''
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <unistd.h>
#ifdef SDL2
extern int SDL_Init(uint32_t);
#else
extern bool SDL_Init(uint32_t);
#endif
extern int SDL_PollEvent(void *);
extern void SDL_Quit(void);
int main(void) {
#ifdef SDL2
    if(SDL_Init(0x4000)!=0) return 2;
#else
    if(!SDL_Init(0x4000)) return 2;
#endif
    puts("initialized"); fflush(stdout);
    for(int i=0;i<100;++i) {
        union {uint64_t align; unsigned char data[128];} e;
        while(SDL_PollEvent(&e)) {
            uint32_t type=*(uint32_t*)e.data;
            if(type!=0x300 && type!=0x301) continue;
#ifdef SDL2
            printf("%u %u %u %u\n",type,*(uint32_t*)(e.data+20),*(uint16_t*)(e.data+24),e.data[12]);
#else
            printf("%u %u %u %u\n",type,*(uint32_t*)(e.data+28),*(uint16_t*)(e.data+32),e.data[36]);
#endif
            fflush(stdout);
        }
        usleep(10000);
    }
    SDL_Quit(); return 0;
}
'''
@unittest.skipUnless(shutil.which('cc'),'C compiler not installed')
class BridgeTests(unittest.TestCase):
    def run_harness(self,source,extra=()):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); (d/'h.c').write_text(source)
            bridge=d/'live.so'; binary=d/'harness'
            subprocess.run(['cc','-shared','-fPIC','-O2','-Wall','-Wextra','-Werror','-o',str(bridge),str(ROOT/'live_bridge.c'),'-ldl','-pthread'],check=True)
            result=subprocess.run(['cc','-O0','-o',str(binary),str(d/'h.c'),*extra],capture_output=True)
            if result.returncode and extra: self.skipTest('Native SDL library not installed')
            self.assertEqual(result.returncode,0,result.stderr)
            fifo=d/'commands'; os.mkfifo(fifo,0o600)
            env=dict(os.environ,LD_PRELOAD=str(bridge),PHONE_CAM_FIFO=str(fifo))
            p=subprocess.Popen([str(binary)],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            try:
                self.assertEqual(p.stdout.readline().strip(),'initialized')
                fd=os.open(fifo,os.O_WRONLY|os.O_NONBLOCK)
                os.write(fd,b'+-Tt'); os.close(fd)
                out,err=p.communicate(timeout=6)
            finally:
                if p.poll() is None: p.kill(); p.communicate()
            self.assertEqual(p.returncode,0,err)
            self.assertIn('PHONE-CAM-LIVE: ready',err)
            rows=[list(map(int,line.split())) for line in out.splitlines()]
            down=[r for r in rows if r[0]==0x300]; up=[r for r in rows if r[0]==0x301]
            self.assertEqual([r[1] for r in down],[0x40000052,0x40000051,0x74,0x74])
            self.assertEqual([r[2] for r in down],[256,256,256,257])
            self.assertEqual(len(up),4); self.assertTrue(all(r[3]==0 for r in up))
    def test_unexported_static_sdl_symbols(self): self.run_harness(STATIC_HARNESS)
    def test_real_sdl3(self): self.run_harness(DYNAMIC_HARNESS,['-l:libSDL3.so.0'])
    def test_real_sdl2(self): self.run_harness(DYNAMIC_HARNESS,['-DSDL2','-l:libSDL2-2.0.so.0'])

if __name__=='__main__': unittest.main()
