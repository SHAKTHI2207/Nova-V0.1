#include <stdio.h>
#include <stdlib.h>

static void nova_print_double(double value) {
    printf("%g\n", value);
}

int main(void)
{

    printf("%s\n", "Hello Nova");
    double age = 20;
    if ((age >= 18))
    {
    printf("%s\n", "Adult");
    }
    return 0;
}
