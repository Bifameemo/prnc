from hashlib import sha512
from math import factorial
from pathlib import Path
from Permutation import *
from random import randint
from typing import Self


class State(NonNegativeInt):
    def __new__(cls, num: int) -> Self:
        assert 0 <= num < number_of_states, 'Expected an integer in [0,%d) for parameter "num". Encountered %d.' % (number_of_states, num)
        return super().__new__(cls, num)


number_of_states: PositiveInt
state: State


def set_number_of_states(num: PositiveInt) -> None:
    global number_of_states
    number_of_states = num
    return None


def initialise_state() -> None:
    global state
    state = State(randint(0, number_of_states - 1))
    return None


def size_of_int_in_bytes(num: NonNegativeInt) -> PositiveInt:
    if num == 0:
        return PositiveInt(1)
    return PositiveInt((num.bit_length() + 7) // 8)


def int_to_bytes(num: NonNegativeInt, length: PositiveInt) -> bytes:
    return num.to_bytes(length)


def get_pseudorandom_int() -> PermutationInt:
    global state
    state_in_bytes = int_to_bytes(state, size_of_int_in_bytes(number_of_states))
    pseudorandom_in_hexadecimal = sha512(state_in_bytes).hexdigest()
    pseudorandom_in_decimal = int(pseudorandom_in_hexadecimal, 16)
    state = State((state + 1) % number_of_states)
    return PermutationInt(pseudorandom_in_decimal % factorial(permutation_length))


def get_pseudorandom_permutation() -> Permutation:
    seed = get_pseudorandom_int()
    return int_to_permutation(seed)


def apply_n_pseudorandom_permutations(n: PositiveInt, string: PermutationStr) -> PermutationStr:
    for _ in range(n):
        permutation = get_pseudorandom_permutation()
        string = permute(permutation, string)
    return string


def apply_n_random_permutations_fast(n: PositiveInt, string: PermutationStr) -> PermutationStr:
    current_directory_path = Path(__file__).parent
    precompute_file_path = Path(
        "%s\\permutation_length_%d_number_of_states_%d_precompute.bin" % (current_directory_path, permutation_length, number_of_states)
    )
    size_of_permutation_in_bytes = size_of_int_in_bytes(NonNegativeInt(factorial(permutation_length) - 1))

    def make_precompute_file() -> None:
        def reset_state() -> State:
            global state
            save_state = state
            state = State(0)
            return save_state

        def restore_state(save_state: State) -> None:
            global state
            state = save_state
            return None

        save_state = reset_state()
        cumulative_permutation: Permutation = Permutation(tuple(range(permutation_length)))
        with precompute_file_path.open("wb") as file:
            for _ in range(number_of_states + 1):
                cumulative_permutation_int = permutation_to_int(cumulative_permutation)
                file.write(int_to_bytes(cumulative_permutation_int, size_of_permutation_in_bytes))
                next_permutation = get_pseudorandom_permutation()
                cumulative_permutation = compose_permutations(next_permutation, cumulative_permutation)
        restore_state(save_state)
        return None

    def get_permutation_at_index_in_file(index: NonNegativeInt) -> Permutation:
        assert index <= number_of_states, 'Expected an integer in [0,%d] for parameter "index". Encountered %d' % (number_of_states, index)
        with precompute_file_path.open("rb") as file:
            file.seek(index * size_of_permutation_in_bytes)
            permutation_bytes = file.read(size_of_permutation_in_bytes)
            permutation_int = PermutationInt.from_bytes(permutation_bytes)
        return int_to_permutation(permutation_int)

    def get_composed_permutation_between_indices_in_file(index_1: NonNegativeInt, index_2: PositiveInt) -> Permutation:
        assert index_1 < index_2, 'Expected parameter "index_1" to be less than parameter "index_2". Encountered %d >= %d.' % (index_1, index_2)
        numerator = get_permutation_at_index_in_file(index_2)
        denominator = get_permutation_at_index_in_file(index_1)
        composed_permutations = compose_permutations(numerator, inverse_permutation(denominator))
        return composed_permutations

    if not precompute_file_path.exists():
        make_precompute_file()

    assert precompute_file_path.exists(), "Precompute file failed to be created at %s" % precompute_file_path
    assert (
        precompute_file_path.stat().st_size == (number_of_states + 1) * size_of_permutation_in_bytes
    ), "Expected precompute file to contain %d bytes. Encountered precompute file of %d bytes." % (
        (number_of_states + 1) * size_of_permutation_in_bytes,
        precompute_file_path.stat().st_size,
    )

    if state + n < number_of_states:
        composed_permutations = get_composed_permutation_between_indices_in_file(state, PositiveInt(state + n))
        return permute(composed_permutations, string)

    permutations_to_end = get_composed_permutation_between_indices_in_file(state, number_of_states)
    string = permute(permutations_to_end, string)

    quotient, remainder = divmod(n - (number_of_states - state), number_of_states)

    all_composed = get_permutation_at_index_in_file(NonNegativeInt(number_of_states))
    string = permute_n_times_fast(all_composed, NonNegativeInt(quotient), string)

    if remainder == 0:
        return string
    remainder_composed = get_composed_permutation_between_indices_in_file(NonNegativeInt(0), PositiveInt(remainder))
    return permute(remainder_composed, string)


def check_n_k_times(n: PositiveInt, k: PositiveInt, flag: PermutationStr) -> list[PermutationStr]:
    global state
    permuted_flags: list[PermutationStr] = []
    for _ in range(k):
        state = State(randint(0, number_of_states - 1))
        permuted_flags.append(apply_n_random_permutations_fast(n, flag))
    return permuted_flags


def get_input(prompt: str) -> PositiveInt:
    user_input = input(prompt)
    assert user_input.isnumeric() and int(user_input) > 0, 'Expected a positive integer for input "n". Encountered %s.' % user_input
    return PositiveInt(int(user_input))


def show(strings: list[PermutationStr]) -> None:
    for string in strings:
        print(string)


def main() -> None:
    set_number_of_states(PositiveInt(2**24))
    initialise_state()

    flag = PermutationStr("grifflesCTF{abcdefghijklmnopqrs}")  # REDACTED
    print("===== PRNC =====")
    user_input = get_input("n = ")
    show(check_n_k_times(user_input, PositiveInt(5), flag))


if __name__ == "__main__":
    main()
