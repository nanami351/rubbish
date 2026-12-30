#include <stdio.h>
#include <unistd.h>

int main(void)
{
    printf("Hello ");
    fflush(stdout);
    sleep(5);
    printf("world\n");
    return (0);
}