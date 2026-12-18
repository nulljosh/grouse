#include <stdio.h>
#include <string.h>

/* A toy packer. The key never exists in the file: at startup a decoder loop builds it in
 * memory from scrambled bytes (XOR, then subtract), and only then compares. strings shows
 * nothing useful and the stored bytes are not the key, so let it unpack and read the memory. */
int main(void) {
    static const unsigned char packed[9] = {0x59, 0x62, 0x5C, 0x78, 0x6F, 0x67, 0x01, 0x61, 0x69};
    char key[10];
    for (size_t i = 0; i < sizeof(packed); i++)
        key[i] = (char)((packed[i] ^ 0x3C) - 0x10);
    key[sizeof(packed)] = 0;

    char buf[64];
    printf("serial: ");
    if (!fgets(buf, sizeof(buf), stdin)) return 1;
    buf[strcspn(buf, "\n")] = 0;
    printf(strcmp(buf, key) == 0 ? "valid\n" : "invalid\n");
    return 0;
}
