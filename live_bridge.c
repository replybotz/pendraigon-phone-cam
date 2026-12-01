/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 Wolf Bishop
 * Private SDL2/SDL3 event bridge for scrcpy camera controls.
 * Commands stay inside the child process; no desktop input injection.
 * SDL ABI declarations adapted from SDL headers; see licenses/SDL-zlib.txt.
 * This is an independent bridge, not an SDL or scrcpy distribution.
 * https://github.com/libsdl-org/SDL/blob/release-3.2.0/include/SDL3/SDL_events.h
 */
#define _GNU_SOURCE
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <dlfcn.h>
#include <pthread.h>
#include <poll.h>
#include <sys/stat.h>
#include <sys/mman.h>
#include <elf.h>
#include <link.h>

/* Official portable scrcpy builds link SDL statically but retain an ELF
 * symbol table. Resolve their own SDL functions without patching the binary.
 * Unknown/stripped builds fail closed: live controls stay unavailable.
 */
static int main_base(struct dl_phdr_info *info, size_t size, void *data) {
    (void)size;
    if (!info->dlpi_name || !info->dlpi_name[0]) {
        *(uintptr_t *)data=info->dlpi_addr; return 1;
    }
    return 0;
}
static bool within(size_t offset,size_t length,size_t total) {
    return offset<=total && length<=total-offset;
}
static void *resolve(const char *name) {
    void *result=dlsym(RTLD_DEFAULT,name);
    if(result) return result;
#if __SIZEOF_POINTER__ == 8
    int fd=open("/proc/self/exe",O_RDONLY|O_CLOEXEC);
    struct stat st;
    if(fd<0) return NULL;
    if(fstat(fd,&st) || st.st_size<(off_t)sizeof(Elf64_Ehdr)) {close(fd); return NULL;}
    size_t n=(size_t)st.st_size;
    const unsigned char *bytes=mmap(NULL,n,PROT_READ,MAP_PRIVATE,fd,0);
    close(fd);
    if(bytes==MAP_FAILED) return NULL;
    const Elf64_Ehdr *eh=(const Elf64_Ehdr *)bytes;
    if(memcmp(eh->e_ident,ELFMAG,SELFMAG) || eh->e_ident[EI_CLASS]!=ELFCLASS64
       || eh->e_ident[EI_DATA]!=ELFDATA2LSB || eh->e_shentsize!=sizeof(Elf64_Shdr)
       || !within(eh->e_shoff,(size_t)eh->e_shnum*sizeof(Elf64_Shdr),n)) goto end;
    const Elf64_Shdr *sections=(const Elf64_Shdr *)(bytes+eh->e_shoff);
    uintptr_t base=0; dl_iterate_phdr(main_base,&base);
    for(size_t i=0;i<eh->e_shnum && !result;i++) {
        const Elf64_Shdr *sec=&sections[i];
        if(sec->sh_type!=SHT_SYMTAB || sec->sh_entsize!=sizeof(Elf64_Sym)
           || sec->sh_link>=eh->e_shnum || !within(sec->sh_offset,sec->sh_size,n)) continue;
        const Elf64_Shdr *strings=&sections[sec->sh_link];
        if(!within(strings->sh_offset,strings->sh_size,n)) continue;
        const Elf64_Sym *syms=(const Elf64_Sym *)(bytes+sec->sh_offset);
        const char *strs=(const char *)(bytes+strings->sh_offset);
        for(size_t j=0;j<sec->sh_size/sizeof(Elf64_Sym);j++) {
            const Elf64_Sym *sym=&syms[j];
            if(sym->st_shndx==SHN_UNDEF || ELF64_ST_TYPE(sym->st_info)!=STT_FUNC
               || sym->st_name>=strings->sh_size) continue;
            const char *candidate=strs+sym->st_name;
            if(!memchr(candidate,0,strings->sh_size-sym->st_name)) continue;
            if(!strcmp(candidate,name)) {result=(void *)(base+sym->st_value); break;}
        }
    }
end:
    munmap((void *)bytes,n);
#endif
    return result;
}

typedef struct {
    uint32_t type, reserved;
    uint64_t timestamp;
    uint32_t windowID, which, scancode, key;
    uint16_t mod, raw;
    bool down, repeat;
} KeyboardEvent;
typedef union { uint32_t type; KeyboardEvent key; uint64_t alignment; unsigned char bytes[128]; } Event;
_Static_assert(sizeof(Event)==128, "SDL3 event ABI");
_Static_assert(offsetof(KeyboardEvent, key)==28, "SDL3 key ABI");
_Static_assert(offsetof(KeyboardEvent, mod)==32, "SDL3 modifier ABI");

typedef struct {
    uint32_t type, timestamp, windowID;
    uint8_t state, repeat, padding2, padding3;
    int32_t scancode, key;
    uint16_t mod;
    uint32_t unused;
} KeyboardEvent2;
_Static_assert(sizeof(KeyboardEvent2)==32, "SDL2 keyboard ABI");
_Static_assert(offsetof(KeyboardEvent2, mod)==24, "SDL2 modifier ABI");
static bool (*push_event3)(Event *);
static int (*push_event2)(Event *);
static bool sdl3;
static bool push_key(uint32_t type, uint32_t scancode, uint32_t key, uint16_t mod) {
    Event e={0};
    if (sdl3) {
        e.key.type=type; e.key.scancode=scancode; e.key.key=key;
        e.key.mod=mod; e.key.down=type==0x300;
        return push_event3(&e);
    }
    KeyboardEvent2 e2={0}; e2.type=type; e2.scancode=scancode; e2.key=key;
    e2.mod=mod; e2.state=type==0x300; memcpy(&e,&e2,sizeof(e2));
    return push_event2(&e)==1;
}
static uint32_t (*was_init)(uint32_t);
static int command_fd = -1;

static void *worker(void *unused) {
    (void) unused;
    // SDL_INIT_EVENTS = 0x4000; commands may be queued only after init.
    while (!(was_init(0x4000) & 0x4000)) usleep(20000);
    fprintf(stderr, "PHONE-CAM-LIVE: ready\n"); fflush(stderr);
    struct pollfd pfd = {.fd=command_fd, .events=POLLIN};
    while (poll(&pfd, 1, -1) >= 0) {
        if (pfd.revents & (POLLERR|POLLNVAL)) break;
        unsigned char buf[64];
        ssize_t n=read(command_fd, buf, sizeof(buf));
        if (n<=0) continue;
        for (ssize_t i=0; i<n; ++i) {
            Event e={0};
            e.key.type=0x300; // SDL_EVENT_KEY_DOWN
            e.key.mod=0x0100; // SDL_KMOD_LALT, configured explicitly in scrcpy
            e.key.down=true;
            switch(buf[i]) {
                case '+': e.key.scancode=82; e.key.key=0x40000052; break;
                case '-': e.key.scancode=81; e.key.key=0x40000051; break;
                case 'T': e.key.scancode=23; e.key.key=0x74; break;
                case 't': e.key.scancode=23; e.key.key=0x74; e.key.mod|=1; break;
                default: continue;
            }
            if (!push_key(e.key.type,e.key.scancode,e.key.key,e.key.mod)) {
                fprintf(stderr,"PHONE-CAM-LIVE: event rejected\n"); fflush(stderr);
            }
            e.key.type=0x301; e.key.down=false;
            push_key(e.key.type,e.key.scancode,e.key.key,e.key.mod);
        }
    }
    return NULL;
}

__attribute__((constructor)) static void initialize(void) {
    const char *path=getenv("PHONE_CAM_FIFO");
    if (!path) return;
    // Only activate in a process linked with SDL. ADB has no SDL symbols.
    // /proc/self/exe can be a packaged backend renamed by distributors.
    if (!resolve("SDL_WasInit")) return;
    was_init=resolve("SDL_WasInit");
    sdl3=resolve("SDL_GetTicksNS")!=NULL;
    if (sdl3) {
        int (*version)(void)=resolve("SDL_GetVersion");
        if(!version || version()<3000000 || version()>=4000000) return;
        push_event3=resolve("SDL_PushEvent");
        if(!push_event3) return;
    } else {
        struct {uint8_t major,minor,patch;} v={0};
        void (*version)(void *)=resolve("SDL_GetVersion");
        if(!version) return;
        version(&v);
        if(v.major!=2) return;
        push_event2=resolve("SDL_PushEvent");
        if(!push_event2) return;
    }
    command_fd=open(path,O_RDWR|O_NONBLOCK|O_CLOEXEC|O_NOFOLLOW);
    struct stat st;
    if(command_fd<0) return;
    if(fstat(command_fd,&st) || !S_ISFIFO(st.st_mode) || st.st_uid!=getuid() || (st.st_mode&077)) {
        close(command_fd); command_fd=-1; return;
    }
    pthread_t thread;
    if(pthread_create(&thread,NULL,worker,NULL)) {close(command_fd); command_fd=-1; return;}
    pthread_detach(thread);
}
