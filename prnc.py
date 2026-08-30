from hashlib import sha512
from math import factorial
from pathlib import Path
from random import randint
from typing import Self

type Permutation = tuple[int, ...]


class NonNegativeInt(int):
    def __new__(cls, num: int) -> Self:
        assert num >= 0, 'Expected a non-negative integer for parameter "num". Encountered %d.' % num
        return int.__new__(cls, num)


class PositiveInt(NonNegativeInt):
    def __new__(cls, num: int) -> Self:
        assert num > 0, 'Expected a positive integer for parameter "num". Encountered %d.' % num
        return int.__new__(cls, num)


PERMUTATION_LENGTH = PositiveInt(32)


class PermutationInt(NonNegativeInt):
    def __new__(cls, num: int) -> Self:
        assert 0 <= num < factorial(PERMUTATION_LENGTH), 'Expected an integer in [0, %d) for parameter "num". Encountered %d.' % (
            factorial(PERMUTATION_LENGTH),
            num,
        )
        return int.__new__(cls, num)


class PermutationStr(str):
    def __new__(cls, string: str) -> Self:
        assert len(string) == PERMUTATION_LENGTH, 'Expected a string of length %d. Encountered a string "%s" of length %d.' % (
            PERMUTATION_LENGTH,
            string,
            len(string),
        )
        return str.__new__(cls, string)


class State(PositiveInt):
    def __new__(cls, num: int) -> Self:
        assert 0 <= num < STATE_SIZE, 'Expected an integer in [0,%d) for parameter "num". Encountered %d.' % (STATE_SIZE, num)
        return int.__new__(cls, num)


STATE_SIZE = PositiveInt(2**24)
state = State(randint(0, STATE_SIZE - 1))


def int_size_bytes(num: NonNegativeInt) -> PositiveInt:
    if num == 0:
        return PositiveInt(1)
    return PositiveInt((num.bit_length() + 7) // 8)


def int_to_bytes(num: NonNegativeInt, length: PositiveInt) -> bytes:
    return num.to_bytes(length)


def get_pseudorandom_int() -> PermutationInt:
    global state
    pseudorandom_hexadecimal = sha512(int_to_bytes(state, int_size_bytes(STATE_SIZE))).hexdigest()
    pseudorandom_decimal = int(pseudorandom_hexadecimal, 16)
    state = State((state + 1) % STATE_SIZE)
    return PermutationInt(pseudorandom_decimal % factorial(PERMUTATION_LENGTH))


def int_to_permutation(num: PermutationInt) -> Permutation:
    # see https://en.wikipedia.org/wiki/Lehmer_code for algorithm details
    remaining = [*range(PERMUTATION_LENGTH)]
    remainder = num
    indices: list[int] = []

    for i in range(PERMUTATION_LENGTH - 1, -1, -1):
        index, remainder = divmod(remainder, factorial(i))
        indices.append(remaining.pop(index))

    return tuple(indices)


def permute(permutation: Permutation, string: PermutationStr) -> PermutationStr:
    permuted_string = ""
    for index in permutation:
        permuted_string += string[index]
    return PermutationStr(permuted_string)


def apply_n_random_permutations(n: PositiveInt, string: PermutationStr) -> PermutationStr:
    for _ in range(n):
        seed = get_pseudorandom_int()
        permutation = int_to_permutation(seed)
        string = permute(permutation, string)
    return string


def apply_n_random_permutations_fast(n: PositiveInt, string: PermutationStr) -> PermutationStr:
    PERMUTATION_INT_SIZE_BYTES = int_size_bytes(NonNegativeInt(factorial(PERMUTATION_LENGTH) - 1))

    def compose_permutations(permutation_1: Permutation, permutation_2: Permutation) -> Permutation:
        permuted_indices: list[int] = []
        for index in permutation_1:
            permuted_indices.append(permutation_2[index])
        return tuple(permuted_indices)

    def make_precompute_file(file_path: Path) -> None:
        def reset_state() -> State:
            global state
            save_state = state
            state = State(0)
            return save_state

        def restore_state(save_state: State) -> None:
            global state
            state = save_state
            return None

        # see https://en.wikipedia.org/wiki/Factorial_number_system for algorithm details
        def permutation_to_int(permutation: Permutation) -> PermutationInt:
            remainder = [*range(len(permutation))]
            permutation_int = 0
            for i in range(len(permutation)):
                index = remainder.index(permutation[i])
                remainder.pop(index)
                permutation_int += index * factorial(len(permutation) - i - 1)
            return PermutationInt(permutation_int)

        save_state = reset_state()
        cumulative_permutation: Permutation = tuple(range(PERMUTATION_LENGTH))
        with file_path.open("wb") as file:
            for _ in range(STATE_SIZE + 1):
                cumulative_permutation_int = permutation_to_int(cumulative_permutation)
                file.write(int_to_bytes(cumulative_permutation_int, PERMUTATION_INT_SIZE_BYTES))
                seed = get_pseudorandom_int()
                next_permutation = int_to_permutation(seed)
                cumulative_permutation = compose_permutations(next_permutation, cumulative_permutation)
        restore_state(save_state)
        return None

    def get_permutation_at_index(file_path: Path, index: NonNegativeInt) -> Permutation:
        assert index <= STATE_SIZE, 'Expected an integer in [0,%d] for parameter "index". Encountered %d' % (STATE_SIZE, index)
        with file_path.open("rb") as file:
            file.seek(index * PERMUTATION_INT_SIZE_BYTES)
            permutation_bytes = file.read(PERMUTATION_INT_SIZE_BYTES)
            permutation_int = PermutationInt.from_bytes(permutation_bytes)
        return int_to_permutation(permutation_int)

    def permutation_inverse(permutation: Permutation) -> Permutation:
        indices: list[int] = []
        for i in range(PERMUTATION_LENGTH):
            indices.append(permutation.index(i))
        return tuple(indices)

    def apply_permutation_n_times_fast(permutation: Permutation, n: NonNegativeInt, string: PermutationStr) -> PermutationStr:
        while n > 0:
            if n % 2 == 1:
                string = permute(permutation, string)
            permutation = compose_permutations(permutation, permutation)
            n = NonNegativeInt(n // 2)
        return string

    def get_permutations_between_indices(file_path: Path, index_1: NonNegativeInt, index_2: PositiveInt) -> Permutation:
        assert index_1 < index_2, 'Expected parameter "index_1" to be less than parameter "index_2". Encountered %d >= %d.' % (index_1, index_2)
        numerator = get_permutation_at_index(precompute_file_path, index_2)
        denominator = get_permutation_at_index(precompute_file_path, index_1)
        composed_permutations = compose_permutations(numerator, permutation_inverse(denominator))
        return composed_permutations

    current_directory_path = Path(__file__).parent
    precompute_file_path = Path("%s\\permutation_length_%d_state_size_%d_precompute.bin" % (current_directory_path, PERMUTATION_LENGTH, STATE_SIZE))
    if not precompute_file_path.exists():
        make_precompute_file(precompute_file_path)

    assert precompute_file_path.exists(), "Precompute file failed to be created at %s" % precompute_file_path
    assert (
        precompute_file_path.stat().st_size == (STATE_SIZE + 1) * PERMUTATION_INT_SIZE_BYTES
    ), "Expected precompute file to contain %d bytes. Encountered precompute file of %d bytes." % (
        precompute_file_path.stat().st_size,
        (STATE_SIZE + 1) * PERMUTATION_INT_SIZE_BYTES,
    )

    if state + n < STATE_SIZE:
        composed_permutations = get_permutations_between_indices(precompute_file_path, state, PositiveInt(state + n))
        return permute(composed_permutations, string)

    permutations_to_end = get_permutations_between_indices(precompute_file_path, state, STATE_SIZE)
    string = permute(permutations_to_end, string)

    quotient, remainder = divmod(n - (STATE_SIZE - state), STATE_SIZE)

    all_composed = get_permutation_at_index(precompute_file_path, NonNegativeInt(STATE_SIZE))
    string = apply_permutation_n_times_fast(all_composed, NonNegativeInt(quotient), string)

    if remainder == 0:
        return string
    remainder_composed = get_permutations_between_indices(precompute_file_path, NonNegativeInt(0), PositiveInt(remainder))
    return permute(remainder_composed, string)


def check_n_k_times(n: PositiveInt, k: PositiveInt, flag: PermutationStr) -> list[PermutationStr]:
    global state
    permuted_flags: list[PermutationStr] = []
    for _ in range(k):
        state = State(randint(0, STATE_SIZE - 1))
        permuted_flags.append(apply_n_random_permutations_fast(n, flag))
    return permuted_flags


def get_input(prompt: str) -> PositiveInt:
    user_input = input(prompt)
    assert user_input.isnumeric() and int(user_input), 'Expected a positive integer for input "n". Encountered %s.' % user_input
    return PositiveInt(int(user_input))


def show(strings: list[PermutationStr]) -> None:
    for string in strings:
        print(string)


def main() -> None:
    flag = PermutationStr("grifflesCTF{abcdefghijklmnopqrs}")  # REDACTED
    # flag = PermutationStr("ABCDEFG")
    print("===== PRNC =====")
    user_input = get_input("n = ")
    show(check_n_k_times(user_input, PositiveInt(5), flag))


if __name__ == "__main__":
    main()
