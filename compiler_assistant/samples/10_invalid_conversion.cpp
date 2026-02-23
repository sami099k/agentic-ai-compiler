#include <iostream>

int main()
{
    int *p = 0;
    // Invalid static_cast between unrelated pointer types
    double *d = static_cast<double *>(p);
    std::cout << d << std::endl;
    return 0;
}
