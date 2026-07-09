from __future__ import annotations

HEADER = """#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void nova_print_double(double value) {
    printf("%g\\n", value);
}

static char* nova_input(const char* prompt) {
    static char buffer[1024];
    if (prompt != NULL && prompt[0] != '\\0') {
        fputs(prompt, stdout);
        fflush(stdout);
    }
    if (fgets(buffer, sizeof(buffer), stdin) == NULL) {
        buffer[0] = '\\0';
        return buffer;
    }
    buffer[strcspn(buffer, "\\n")] = '\\0';
    return buffer;
}

int main(void)
{
"""

FOOTER = """    return 0;
}
"""
