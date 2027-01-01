#include <iostream>
#include <numeric>
#include <vector>

int main() {
    const std::vector<int> numbers{1, 2, 3, 4, 5};
    const int total = std::accumulate(numbers.begin(), numbers.end(), 0);
    std::cout << "Apple Clang C++20 is ready! Sum = " << total << '\n';
    return total == 15 ? 0 : 1;
}
