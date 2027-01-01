#include <stdio.h>

int main(void) {
    const int answer = 6 * 7;
    printf("Apple Clang C17 is ready! Answer = %d\n", answer);
    return answer == 42 ? 0 : 1;
}
