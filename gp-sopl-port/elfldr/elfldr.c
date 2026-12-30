/* Based on OPL DB's ELF memory handoff (jimmikaelkael, misfire).
 * Academic Free License 3.0. Parent validates all program headers before launch.
 */
#include <tamtypes.h>
#include <kernel.h>
#include <string.h>

typedef struct {
    unsigned char ident[16]; unsigned short type, machine;
    unsigned int version, entry, phoff, shoff, flags;
    unsigned short ehsize, phentsize, phnum, shentsize, shnum, shstrndx;
} gp_ehdr;
typedef struct {
    unsigned int type, offset, vaddr, paddr, filesz, memsz, flags, align;
} gp_phdr;

int main(int argc,char **argv) {
    if (argc!=2 || strncmp(argv[0],"mem:",4)) return 1;
    unsigned int addr=0;
    for (const char *s=argv[0]+4;*s;s++) {
        if (*s<'0'||*s>'9') return 1;
        addr=addr*10+*s-'0';
    }
    if (addr<0x100000 || addr>=0x2000000) return 1;
    unsigned char *b=(unsigned char *)addr;
    gp_ehdr *h=(gp_ehdr *)b;
    gp_phdr *p=(gp_phdr *)(b+h->phoff);
    unsigned int entry=h->entry;
    for (int i=0;i<h->phnum;i++,p++) {
        if (p->type!=1) continue;
        memcpy((void *)p->vaddr,b+p->offset,p->filesz);
        memset((void *)(p->vaddr+p->filesz),0,p->memsz-p->filesz);
    }
    char *args[]={argv[1]};
    FlushCache(0); FlushCache(2);
    ExecPS2((void *)entry,0,1,args);
    return 1;
}

