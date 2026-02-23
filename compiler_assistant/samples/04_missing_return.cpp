#include <iostream>

int always_positive(int x)
{
    if (x < 0)
    {
        return -x;
    }
    // Missing return statement for non-negative case
}

int main()
{
    std::cout << always_positive(5) << std::endl;
    return 0;
}
