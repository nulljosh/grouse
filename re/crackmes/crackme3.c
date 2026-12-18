#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/sysctl.h>

/* Anti-debugging. Before it does anything, the program asks the kernel whether it is being
 * traced, and if a debugger is attached it refuses to check the key at all. Stepping through
 * it in lldb gets you nowhere, so read it statically instead. The key is stored XORed. */
static int being_traced(void) {
    int mib[4] = {CTL_KERN, KERN_PROC, KERN_PROC_PID, getpid()};
    struct kinfo_proc info;
    size_t size = sizeof(info);
    memset(&info, 0, sizeof(info));
    if (sysctl(mib, 4, &info, &size, NULL, 0) != 0) return 0;
    return (info.kp_proc.p_flag & P_TRACED) != 0;
}

int main(void) {
    if (being_traced()) {
        printf("debugger detected\n");
        return 1;
    }
    char buf[64];
    printf("key: ");
    if (!fgets(buf, sizeof(buf), stdin)) return 1;
    buf[strcspn(buf, "\n")] = 0;

    static const unsigned char key[9] = {0xE9, 0x97, 0x8A, 0xF3, 0xF5, 0x93, 0xE4, 0x94, 0xE3};
    if (strlen(buf) != sizeof(key)) {
        printf("invalid\n");
        return 0;
    }
    for (size_t i = 0; i < sizeof(key); i++) {
        if (((unsigned char)buf[i] ^ 0xA7) != key[i]) {
            printf("invalid\n");
            return 0;
        }
    }
    printf("valid\n");
    return 0;
}
