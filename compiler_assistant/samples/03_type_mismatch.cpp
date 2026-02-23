#include <iostream>

int add(int a, int b)
{
    return a + b;
}

int main()
{
    double x = 1.5;
    double y = 2.5;
    // Passing doubles to a function expecting ints
    std::cout << add(x, y) << std::endl;
    return 0;
}
