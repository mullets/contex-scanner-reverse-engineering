/*
 * sbp2_leitura.c — teste de login SBP-2 SÓ DE LEITURA no HP Designjet 815mfp
 * (scanner Contex) pelo FireWire de um Mac com Mac OS X 10.6 (Snow Leopard).
 *
 * O que faz:
 *   sem argumentos  -> só lista as LUNs SBP-2 do barramento e as propriedades
 *                      delas no IORegistry. Não abre nada, não manda nada.
 *   --login         -> faz login SBP-2 na primeira LUN e manda, nesta ordem:
 *                        INQUIRY, REQUEST SENSE, TEST UNIT READY, REQUEST SENSE
 *                      e depois logout. Nenhum desses comandos grava no scanner.
 *                      REQUEST SENSE só lê (e limpa) o erro pendente na sessão.
 *
 * Compilar (Xcode 3.2 instalado):
 *   gcc -arch i386 -Wall -o sbp2_leitura sbp2_leitura.c \
 *       -framework IOKit -framework CoreFoundation
 *
 * Usar:
 *   ./sbp2_leitura            (lista)
 *   ./sbp2_leitura --login    (teste de login)
 *
 * Estado: escrito em 7/dez/2026 sem compilar (não há macOS 10.6 aqui).
 * Se o gcc reclamar de algum nome, mande a foto do erro.
 * As propriedades listadas incluem o GUID do scanner: não publicar.
 */

#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <CoreFoundation/CoreFoundation.h>
#include <IOKit/IOKitLib.h>
#include <IOKit/IOCFPlugIn.h>
#include <IOKit/sbp2/IOFireWireSBP2Lib.h>

#define DIRECAO_ENTRADA 1      /* kIODirectionIn: dados do scanner para o Mac */
#define ESPERA_S        5.0    /* segundos de espera por resposta */

static volatile int g_loginFeito = 0, g_loginOK = 0;
static volatile int g_logoutFeito = 0;
static volatile int g_cmdFeito = 0;
static UInt32 g_evento = 0;
static UInt8  g_status[64];
static UInt32 g_statusLen = 0;

static void hexdump(const char *titulo, const void *dados, UInt32 n)
{
    const UInt8 *b = (const UInt8 *)dados;
    UInt32 i;
    printf("  %s (%u bytes):", titulo, (unsigned)n);
    for (i = 0; i < n; i++) {
        if (i % 16 == 0) printf("\n    ");
        printf("%02x ", b[i]);
    }
    printf("\n");
}

static void imprime_ascii(const char *titulo, const UInt8 *b, int ini, int fim)
{
    int i;
    printf("  %s: \"", titulo);
    for (i = ini; i < fim; i++) putchar((b[i] >= 32 && b[i] < 127) ? b[i] : '.');
    printf("\"\n");
}

/* Decodifica o bloco de status SBP-2 (bytes na ordem do barramento). */
static void decodifica_status(const UInt8 *s, UInt32 n)
{
    if (n < 8) { printf("  bloco de status curto demais\n"); return; }
    {
        int src = (s[0] >> 6) & 3, resp = (s[0] >> 4) & 3;
        int dead = (s[0] >> 3) & 1, len = s[0] & 7;
        printf("  SBP-2: src=%d resp=%d (0=completo) dead=%d len=%d sbp_status=0x%02x\n",
               src, resp, dead, len, s[1]);
    }
    if (n >= 12) {
        /* conjunto de comandos SCSI (SBP-2, anexo): status + sense resumido */
        int sfmt = (s[8] >> 6) & 3, st = s[8] & 0x3f;
        int chave = s[9] & 0x0f;
        printf("  SCSI: sfmt=%d status=0x%02x chave_sense=0x%x ASC=0x%02x ASCQ=0x%02x\n",
               sfmt, st, chave, s[10], s[11]);
    } else {
        printf("  SCSI: sem dados de sense no bloco (status GOOD)\n");
    }
}

static void cb_login(void *refCon, FWSBP2LoginCompleteParamsPtr p)
{
    printf("login: IOReturn=0x%08x geracao=%u\n", (unsigned)p->status, (unsigned)p->generation);
    if (p->statusBlock && p->statusBlockLength)
        hexdump("bloco de status do login", p->statusBlock, p->statusBlockLength);
    g_loginOK = (p->status == kIOReturnSuccess);
    g_loginFeito = 1;
    CFRunLoopStop(CFRunLoopGetCurrent());
}

static void cb_logout(void *refCon, FWSBP2LogoutCompleteParamsPtr p)
{
    printf("logout: IOReturn=0x%08x\n", (unsigned)p->status);
    g_logoutFeito = 1;
    CFRunLoopStop(CFRunLoopGetCurrent());
}

static void cb_status(void *refCon, FWSBP2NotifyParamsPtr p)
{
    g_evento = p->notificationEvent;
    g_statusLen = 0;
    if (p->message && p->length) {
        g_statusLen = p->length > sizeof(g_status) ? sizeof(g_status) : p->length;
        memcpy(g_status, p->message, g_statusLen);
    }
    g_cmdFeito = 1;
    CFRunLoopStop(CFRunLoopGetCurrent());
}

static void cb_nao_solicitado(void *refCon, FWSBP2NotifyParamsPtr p)
{
    printf("status NÃO solicitado do scanner (evento %u)\n", (unsigned)p->notificationEvent);
    if (p->message && p->length) hexdump("status", p->message, p->length);
}

static void espera(volatile int *flag)
{
    CFAbsoluteTime fim = CFAbsoluteTimeGetCurrent() + ESPERA_S;
    while (!*flag && CFAbsoluteTimeGetCurrent() < fim)
        CFRunLoopRunInMode(kCFRunLoopDefaultMode, 0.25, false);
}

/* Manda um CDB de leitura; nbytes = 0 para comando sem dados. */
static void comando(IOFireWireSBP2LibLoginInterface **login, const char *nome,
                    const UInt8 *cdb6, UInt8 *buf, UInt32 nbytes)
{
    IOFireWireSBP2LibORBInterface **orb;
    UInt8 bloco[12];
    UInt32 flags = kFWSBP2CommandCompleteNotify | kFWSBP2CommandNormalORB;

    printf("\n== %s ==\n", nome);
    orb = (IOFireWireSBP2LibORBInterface **)
          (*login)->createORB(login, CFUUIDGetUUIDBytes(kIOFireWireSBP2LibORBInterfaceID));
    if (!orb) { printf("  createORB falhou\n"); return; }

    memset(bloco, 0, sizeof(bloco));
    memcpy(bloco, cdb6, 6);
    (*orb)->setCommandBlock(orb, bloco, sizeof(bloco));
    (*orb)->setCommandTimeout(orb, 3000);

    if (nbytes) {
        FWSBP2VirtualRange r;
        memset(buf, 0, nbytes);
        r.address = (UInt32)(uintptr_t)buf;
        r.length  = nbytes;
        flags |= kFWSBP2CommandTransferDataFromTarget;
        (*orb)->setCommandBuffersAsRanges(orb, &r, 1, DIRECAO_ENTRADA, 0, nbytes);
    }
    (*orb)->setCommandFlags(orb, flags);

    g_cmdFeito = 0;
    if ((*login)->submitORB(login, orb) != kIOReturnSuccess) {
        printf("  submitORB falhou\n");
    } else {
        espera(&g_cmdFeito);
        if (!g_cmdFeito) {
            printf("  sem resposta em %.0f s\n", ESPERA_S);
        } else {
            printf("  evento=%u\n", (unsigned)g_evento);
            if (g_statusLen) {
                hexdump("bloco de status", g_status, g_statusLen);
                decodifica_status(g_status, g_statusLen);
            }
            if (nbytes) hexdump("dados recebidos", buf, nbytes);
        }
    }
    if (nbytes) (*orb)->releaseCommandBuffers(orb);
    (*orb)->Release(orb);
}

static int teste_login(io_service_t lunSvc)
{
    IOCFPlugInInterface **plugin = NULL;
    IOFireWireSBP2LibLUNInterface **lun = NULL;
    IOFireWireSBP2LibLoginInterface **login = NULL;
    SInt32 score;
    UInt8 buf[96];
    static const UInt8 INQUIRY[6]  = { 0x12, 0, 0, 0, 36, 0 };
    static const UInt8 SENSE[6]    = { 0x03, 0, 0, 0, 18, 0 };
    static const UInt8 TUR[6]      = { 0x00, 0, 0, 0, 0, 0 };

    if (IOCreatePlugInInterfaceForService(lunSvc, kIOFireWireSBP2LibTypeID,
            kIOCFPlugInInterfaceID, &plugin, &score) != kIOReturnSuccess || !plugin) {
        printf("não abriu o plug-in SBP-2 da LUN\n"); return 1;
    }
    (*plugin)->QueryInterface(plugin, CFUUIDGetUUIDBytes(kIOFireWireSBP2LibLUNInterfaceID),
                              (LPVOID *)&lun);
    IODestroyPlugInInterface(plugin);
    if (!lun) { printf("sem interface de LUN\n"); return 1; }

    {
        IOReturn r = (*lun)->open(lun);
        printf("open da LUN: 0x%08x%s\n", (unsigned)r,
               r == kIOReturnExclusiveAccess ? " (outro driver já está com ela)" : "");
        if (r != kIOReturnSuccess) { (*lun)->Release(lun); return 1; }
    }
    (*lun)->addCallbackDispatcherToRunLoop(lun, CFRunLoopGetCurrent());

    login = (IOFireWireSBP2LibLoginInterface **)
            (*lun)->createLogin(lun, CFUUIDGetUUIDBytes(kIOFireWireSBP2LibLoginInterfaceID));
    if (!login) { printf("createLogin falhou\n"); (*lun)->close(lun); (*lun)->Release(lun); return 1; }

    (*login)->setLoginCallback(login, NULL, cb_login);
    (*login)->setLogoutCallback(login, NULL, cb_logout);
    (*login)->setStatusNotify(login, NULL, cb_status);
    (*login)->setUnsolicitedStatusNotify(login, NULL, cb_nao_solicitado);

    printf("enviando login...\n");
    if ((*login)->submitLogin(login) == kIOReturnSuccess) espera(&g_loginFeito);
    if (!g_loginFeito) printf("login: sem resposta em %.0f s\n", ESPERA_S);

    if (g_loginOK) {
        comando(login, "INQUIRY", INQUIRY, buf, 36);
        if (g_cmdFeito) {
            imprime_ascii("fabricante", buf, 8, 16);
            imprime_ascii("produto", buf, 16, 32);
            imprime_ascii("revisão", buf, 32, 36);
        }
        comando(login, "REQUEST SENSE (antes)", SENSE, buf, 18);
        if (g_cmdFeito)
            printf("  sense: chave=0x%x ASC=0x%02x ASCQ=0x%02x\n", buf[2] & 0x0f, buf[12], buf[13]);
        comando(login, "TEST UNIT READY", TUR, NULL, 0);
        comando(login, "REQUEST SENSE (depois)", SENSE, buf, 18);
        if (g_cmdFeito)
            printf("  sense: chave=0x%x ASC=0x%02x ASCQ=0x%02x\n", buf[2] & 0x0f, buf[12], buf[13]);

        printf("\nenviando logout...\n");
        if ((*login)->submitLogout(login) == kIOReturnSuccess) espera(&g_logoutFeito);
    }

    (*login)->Release(login);
    (*lun)->close(lun);
    (*lun)->Release(lun);
    return g_loginOK ? 0 : 2;
}

int main(int argc, char **argv)
{
    int fazerLogin = (argc > 1 && strcmp(argv[1], "--login") == 0);
    io_iterator_t it;
    io_service_t svc, primeira = 0;
    int n = 0, ret = 0;

    if (IOServiceGetMatchingServices(kIOMasterPortDefault,
            IOServiceMatching("IOFireWireSBP2LUN"), &it) != kIOReturnSuccess) {
        printf("IOServiceGetMatchingServices falhou\n"); return 1;
    }
    while ((svc = IOIteratorNext(it))) {
        CFMutableDictionaryRef props = NULL;
        n++;
        printf("--- LUN SBP-2 #%d ---\n", n);
        if (IORegistryEntryCreateCFProperties(svc, &props, kCFAllocatorDefault, 0) == kIOReturnSuccess
            && props) {
            CFShow(props);
            CFRelease(props);
        }
        if (!primeira) primeira = svc; else IOObjectRelease(svc);
    }
    IOObjectRelease(it);

    if (n == 0) {
        printf("Nenhuma LUN SBP-2 no IORegistry. O scanner está ligado e aparece no System Profiler?\n");
        return 1;
    }
    if (fazerLogin) {
        printf("\n=== teste de login na LUN #1 ===\n");
        ret = teste_login(primeira);
    } else {
        printf("\nSó listagem. Para o teste de login: ./sbp2_leitura --login\n");
    }
    IOObjectRelease(primeira);
    return ret;
}
