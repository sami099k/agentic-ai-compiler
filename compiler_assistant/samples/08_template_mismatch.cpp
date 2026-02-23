#include <vector>

int main()
{
    std::vector<int> v;
    // push_back expects an int, but a const char* is provided
    v.push_back("hello");
    return 0;
}
