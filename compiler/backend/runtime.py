from __future__ import annotations


RUNTIME_HEADER = """#include <stdio.h>
#include <stdlib.h>

static void nova_print_double(double value) {
    printf("%g\\n", value);
}
"""
