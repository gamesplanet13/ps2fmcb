/*
 * Games Planet PS1 menu integration, based on legacy OPL DB/ELM behavior.
 * Academic Free License 3.0. POPStarter and POPS are not distributed here.
 */
#include "include/opl.h"
#include "include/lang.h"
#include "include/gui.h"
#include "include/textures.h"
#include "include/bdmsupport.h"
#include "include/ps1support.h"
#define NEWLIB_PORT_AWARE
#include <fileXio_rpc.h>
#include <kernel.h>
#include <sifrpc.h>
#include <fcntl.h>
#include <unistd.h>
#include <strings.h>

#define GP_MAX_GAMES 2048
#define GP_PATH 256
#define GP_MAX_ELF (8 * 1024 * 1024)

typedef struct {
    char id[12], title[128], file[GP_PATH], loader[GP_PATH], arg[GP_PATH];
    short mode;
} ps1_game;
static ps1_game *games;
static int count, dirty = 1;

typedef struct {
    unsigned char ident[16]; unsigned short type, machine;
    unsigned int version, entry, phoff, shoff, flags;
    unsigned short ehsize, phentsize, phnum, shentsize, shnum, shstrndx;
} gp_ehdr;
typedef struct {
    unsigned int type, offset, vaddr, paddr, filesz, memsz, flags, align;
} gp_phdr;
extern unsigned char gp_elfldr_elf[];
extern unsigned int size_gp_elfldr_elf;

static int exists(const char *p) {
    int fd = open(p, O_RDONLY, 0);
    if (fd < 0) return 0;
    close(fd);
    return 1;
}
static void clear(void) { free(games); games = NULL; count = 0; }
void ps1MarkDirty(void) { dirty = 1; }
static void init(item_list_t *s) { s->enabled = 1; dirty = 1; }
static int needs(item_list_t *s) { return dirty; }
static int add(const char *name, const char *file, const char *loader,
               const char *arg, int mode) {
    size_t n = strlen(name);
    if (n < 17 || n >= 124 || strcasecmp(name+n-4,".VCD") ||
        name[4]!='_' || name[8]!='.' || name[11]!='.' ||
        strlen(file)>=GP_PATH || strlen(arg)>=GP_PATH || strlen(loader)>=GP_PATH)
        return 0;
    for (int i=0;i<count;i++) if (games[i].mode==mode && !strcmp(games[i].file,file)) return 0;
    if (count >= GP_MAX_GAMES) return 0;
    ps1_game *p = realloc(games, (count+1)*sizeof(*p));
    if (!p) return 0;
    games=p; p=&games[count++]; memset(p,0,sizeof(*p));
    memcpy(p->id,name,11);
    memcpy(p->title,name+12,n-16);
    strcpy(p->file,file); strcpy(p->loader,loader); strcpy(p->arg,arg); p->mode=mode;
    return 1;
}
static void scan(const char *dir, const char *loader, const char *fake,
                 const char *fileprefix, const char *elfprefix, int mode) {
    int fd=fileXioDopen(dir);
    if (fd<0) return;
    iox_dirent_t ent;
    while (fileXioDread(fd,&ent)>0) {
        char path[GP_PATH], arg[GP_PATH];
        size_t n=strlen(ent.name);
        if (n<17 || n>=124 || strcasecmp(ent.name+n-4,".VCD")) continue;
        int a=snprintf(path,sizeof(path),"%s%s",fileprefix,ent.name);
        int b=snprintf(arg,sizeof(arg),"%s%s%.*s.ELF",fake,elfprefix,(int)n-4,ent.name);
        if (a<0 || a>=sizeof(path) || b<0 || b>=sizeof(arg)) continue;
        add(ent.name,path,loader,arg,mode);
    }
    fileXioDclose(fd);
}
static void scanDevice(item_list_t *dev) {
    const char *prefix=dev->itemGetPrefix(dev);
    if (!prefix || !*prefix) return;
    char loader[GP_PATH], dir[GP_PATH];
    if (snprintf(loader,sizeof(loader),"%sPOPS/POPSTARTER.ELF",prefix)>=sizeof(loader)) return;
    if (!exists(loader)) return;
    if (dev->mode==HDD_MODE) {
        int fd=fileXioDopen("hdd0:");
        if (fd<0) return;
        iox_dirent_t ent;
        while (fileXioDread(fd,&ent)>0) {
            if (strncmp(ent.name,"__.POPS",7)) continue;
            char partition[GP_PATH], fileprefix[GP_PATH];
            if (snprintf(partition,sizeof(partition),"hdd0:%s",ent.name)>=sizeof(partition)) continue;
            if (fileXioMount("pfs1:",partition,O_RDONLY)>=0) {
                snprintf(fileprefix,sizeof(fileprefix),"%.240s/",partition);
                scan("pfs1:/",loader,"pfs1:",fileprefix,"",dev->mode);
                fileXioUmount("pfs1:");
            }
        }
        fileXioDclose(fd);
        return;
    }
    if (dev->mode < ETH_MODE) {
        bdm_device_data_t *bdm=dev->priv;
        if (!bdm || bdm->bdmDeviceType!=BDM_TYPE_USB) return;
    }
    for (int i=-1;i<10;i++) {
        int n=i<0 ? snprintf(dir,sizeof(dir),"%sPOPS/",prefix) :
                    snprintf(dir,sizeof(dir),"%sPOPS%d/",prefix,i);
        if (n<0 || n>=sizeof(dir)) continue;
        scan(dir,loader,dir,dir,dev->mode==ETH_MODE ? "SB." : "XX.",dev->mode);
    }
}
static int update(item_list_t *s) {
    clear(); dirty=0;
    for (int i=BDM_MODE;i<=HDD_MODE;i++) {
        item_list_t *d=oplPS1Device(i);
        if (d && d->itemGetPrefix) scanDevice(d);
    }
    return count;
}
static int getCount(item_list_t *s) { return count; }
static char *name(item_list_t *s,int i) { return games[i].title; }
static int nameLen(item_list_t *s,int i) { return strlen(games[i].title); }
static char *startup(item_list_t *s,int i) { return games[i].id; }
static int text(item_list_t *s) { return _STR_GP_PS1_GAMES; }
static int icon(item_list_t *s) { return APP_ICON; }
static void noDelete(item_list_t *s,int i) { guiMsgBox("PS1 list is read-only.",0,NULL); }
static void noRename(item_list_t *s,int i,char *n) { noDelete(s,i); }
static config_set_t *getConfig(item_list_t *s,int i) {
    config_set_t *c=configAlloc(0,NULL,NULL);
    configSetStr(c,CONFIG_ITEM_NAME,games[i].title);
    configSetStr(c,CONFIG_ITEM_LONGNAME,games[i].title);
    configSetStr(c,CONFIG_ITEM_STARTUP,games[i].id);
    configSetStr(c,CONFIG_ITEM_MEDIA,"PS1");
    configSetStr(c,CONFIG_ITEM_FORMAT,"VCD");
    return c;
}
static int art(item_list_t *s,char *folder,int relative,char *value,char *suffix,GSTEXTURE *tex,short psm) {
    for (int i=0;i<count;i++) {
        if (strcmp(games[i].id,value)) continue;
        item_list_t *d=oplPS1Device(games[i].mode);
        if (d && d->itemGetImage) {
            int rc=d->itemGetImage(d,folder,relative,value,suffix,tex,psm);
            if (rc>=0) return rc;
        }
    }
    for (int i=BDM_MODE;i<=HDD_MODE;i++) {
        item_list_t *d=oplPS1Device(i);
        if (d && d->itemGetImage) {
            int rc=d->itemGetImage(d,folder,relative,value,suffix,tex,psm);
            if (rc>=0) return rc;
        }
    }
    return -1;
}
static void cleanup(item_list_t *s,int ex) { clear(); dirty=1; }
static void ps1Shutdown(item_list_t *s) { cleanup(s,0); }

/* Verify every segment before making an irreversible jump. No writes to disk. */
static int valid(const unsigned char *b,unsigned int size,int low) {
    if (size<sizeof(gp_ehdr)) return 0;
    const gp_ehdr *h=(const gp_ehdr *)b;
    if (memcmp(h->ident,"\177ELF",4) || h->ident[4]!=1 || h->ident[5]!=1 ||
        h->machine!=8 || h->phentsize!=sizeof(gp_phdr) || !h->phnum ||
        h->phoff>size || h->phnum>(size-h->phoff)/sizeof(gp_phdr)) return 0;
    const gp_phdr *p=(const gp_phdr *)(b+h->phoff);
    unsigned int lo=low?0x00082000:0x00100000, hi=low?0x00096000:0x02000000;
    int entry=0;
    for (int i=0;i<h->phnum;i++,p++) {
        if (p->type!=1) continue;
        if (p->filesz>p->memsz || p->offset>size || p->filesz>size-p->offset ||
            p->vaddr<lo || p->vaddr>=hi || p->memsz>hi-p->vaddr) return 0;
        if (!low && p->vaddr<(unsigned int)b+size && (unsigned int)b<p->vaddr+p->memsz) return 0;
        if (h->entry>=p->vaddr && h->entry<p->vaddr+p->filesz) entry=1;
    }
    return entry;
}
static void launch(item_list_t *s,int i,config_set_t *c) {
    if (i<0 || i>=count) return;
    char arg[GP_PATH], param[32];
    int mode=games[i].mode;
    strcpy(arg,games[i].arg);
    if (mode!=HDD_MODE && !exists(games[i].file)) {
        guiMsgBox("VCD not found.",0,NULL); return;
    }
    int fd=fileXioOpen(games[i].loader,O_RDONLY,0);
    if (fd<0) { guiMsgBox("POPSTARTER.ELF not found.",0,NULL); return; }
    int size=fileXioLseek(fd,0,SEEK_END);
    if (fileXioLseek(fd,0,SEEK_SET)<0) { fileXioClose(fd); guiMsgBox("POPStarter ELF seek failed.",0,NULL); return; }
    unsigned char *b=size>0 && size<=GP_MAX_ELF ? malloc(size):NULL;
    int got=0;
    while (b && got<size) { int n=fileXioRead(fd,b+got,size-got); if(n<=0) break; got+=n; }
    fileXioClose(fd);
    if (!b || got!=size || !valid(b,size,0) || !valid(gp_elfldr_elf,size_gp_elfldr_elf,1)) {
        free(b); guiMsgBox("POPStarter ELF is invalid or overlaps loader memory.",0,NULL); return;
    }
    snprintf(param,sizeof(param),"mem:%u",(unsigned int)b);
    deinit(UNMOUNT_EXCEPTION,mode);
    gp_ehdr *h=(gp_ehdr *)gp_elfldr_elf;
    gp_phdr *p=(gp_phdr *)(gp_elfldr_elf+h->phoff);
    for (int n=0;n<h->phnum;n++,p++) if(p->type==1) {
        memcpy((void *)p->vaddr,gp_elfldr_elf+p->offset,p->filesz);
        memset((void *)(p->vaddr+p->filesz),0,p->memsz-p->filesz);
    }
    fileXioExit(); SifExitRpc();
    char *argv[]={param,arg};
    FlushCache(0); FlushCache(2);
    ExecPS2((void *)h->entry,0,2,argv);
}
static item_list_t list={
    .mode=PS1_MODE,.appsPriority=-1,.flags=MODE_FLAG_NO_COMPAT|MODE_FLAG_NO_UPDATE,
    .delay=MENU_MIN_INACTIVE_FRAMES,.updateDelay=MENU_UPD_DELAY_GENREFRESH,
    .itemTextId=text,.itemInit=init,.itemNeedsUpdate=needs,.itemUpdate=update,
    .itemGetCount=getCount,.itemGetName=name,.itemGetNameLength=nameLen,
    .itemGetStartup=startup,.itemDelete=noDelete,.itemRename=noRename,.itemLaunch=launch,
    .itemGetConfig=getConfig,.itemGetImage=art,.itemCleanUp=cleanup,.itemShutdown=ps1Shutdown,.itemIconId=icon
};
item_list_t *ps1GetObject(void) { return &list; }

