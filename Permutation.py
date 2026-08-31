from math import factorial
from typing import Self

# see https://en.wikipedia.org/wiki/Lehmer_code for algorithm details
# DecimalInt ~~ PermutationInt == Permutation
# an integer in decimal can be converted to an integer representing a permutation by converting it to factoradic base
# an integer representing a permutation can be interpreted as a permutation by reading the elements as indices (see permute())


class NonNegativeInt(int):
    def __new__(cls, num: int) -> Self:
        assert num >= 0, 'Expected a non-negative integer for parameter "num". Encountered %d.' % num
        return super().__new__(cls, num)


class PositiveInt(NonNegativeInt):
    def __new__(cls, num: int) -> Self:
        assert num > 0, 'Expected a positive integer for parameter "num". Encountered %d.' % num
        return super().__new__(cls, num)


class Permutation(tuple[int, ...]):
    def __new__(cls, permutation: tuple[int, ...] | list[int]) -> Self:
        assert len(permutation) == permutation_length and set(permutation) == set(
            range(permutation_length)
        ), "Expected a %d-tuple of integers in [0,%d). Encountered %s" % (permutation_length, permutation_length, permutation)
        return super().__new__(cls, permutation)


class PermutationInt(NonNegativeInt):
    def __new__(cls, num: int) -> Self:
        assert 0 <= num < factorial(permutation_length), 'Expected an integer in [0, %d) for parameter "num". Encountered %d.' % (
            factorial(permutation_length),
            num,
        )
        return super().__new__(cls, num)


class PermutationStr(str):
    def __new__(cls, string: str) -> Self:
        assert len(string) == permutation_length, 'Expected a string of length %d. Encountered a string "%s" of length %d.' % (
            permutation_length,
            string,
            len(string),
        )
        return super().__new__(cls, string)


def int_to_permutation(num: PermutationInt) -> Permutation:
    remaining = [*range(permutation_length)]
    remainder = num
    indices: list[int] = []

    for i in range(permutation_length - 1, -1, -1):
        index, remainder = divmod(remainder, factorial(i))
        indices.append(remaining.pop(index))

    return Permutation(indices)


def permutation_to_int(permutation: Permutation) -> PermutationInt:
    remainder = [*range(len(permutation))]
    permutation_int = 0
    for i in range(len(permutation)):
        index = remainder.index(permutation[i])
        remainder.pop(index)
        permutation_int += index * factorial(len(permutation) - i - 1)
    return PermutationInt(permutation_int)


def permute(permutation: Permutation, string: PermutationStr) -> PermutationStr:
    permuted_string = ""
    for index in permutation:
        permuted_string += string[index]
    return PermutationStr(permuted_string)


def permute_n_times_fast(permutation: Permutation, n: NonNegativeInt, string: PermutationStr) -> PermutationStr:
    while n > 0:
        if n % 2 == 1:
            string = permute(permutation, string)
        permutation = compose_permutations(permutation, permutation)
        n = NonNegativeInt(n // 2)
    return string


def compose_permutations(permutation_1: Permutation, permutation_2: Permutation) -> Permutation:
    permuted_indices: list[int] = []
    for index in permutation_1:
        permuted_indices.append(permutation_2[index])
    return Permutation(permuted_indices)


def inverse_permutation(permutation: Permutation) -> Permutation:
    indices: list[int] = []
    for i in range(permutation_length):
        indices.append(permutation.index(i))
    return Permutation(indices)


permutation_length = PositiveInt(32)
