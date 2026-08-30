#include <iostream>
#include <random>
#include <string>

unsigned int factorials[13] = {1, 1, 2, 6, 24,
                               120, 720, 5040, 40320, 362880,
                               3628800, 39916800, 479001600};

void permute(unsigned int seed, std::string &flag)
{
  for (int i = flag.size(); i > 0; --i)
  {
    unsigned int fac = factorials[i - 1];
    int index = seed / fac;
    seed %= fac;
    flag.push_back(flag[index]);
    flag.erase(index, 1);
  }
}

void permute_n_times(unsigned int n, std::string &flag)
{
  std::random_device rd;
  std::linear_congruential_engine<unsigned int, 119, 1, 359> engine(rd());
  for (int _ = 0; _ < n; _++)
    permute(engine() * 1334266, flag);
}

void check(unsigned int n, std::string &flag)
{
  if (n == 0)
    return;
  std::string copy = flag;
  bool all_correct = true;
  for (int _ = 0; _ < 10; _++)
  {
    permute_n_times(n, flag);
    if (flag != copy)
    {
      std::cout << flag << '\n';
      all_correct = false;
    }
  }
  if (all_correct)
    std::cout << flag << '\n';
}

int main()
{
  std::cout << "===== PRNC =====\n";
  std::string flag = "REEEDAAACTED"; // REDACTED
  unsigned int n;
  std::cin >> n;
  std::cout << "n = " << n << '\n';
  check(n, flag);
}