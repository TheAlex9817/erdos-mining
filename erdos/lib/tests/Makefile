CXX ?= g++
CXXFLAGS ?= -O2 -std=c++17 -Wall -Wextra -Werror -pthread
INC := -I../include
TESTS := test_bitset_graph test_exact test_parallel test_stats

.PHONY: all test clean
all: $(TESTS)

$(TESTS): %: %.cpp check.hpp
	$(CXX) $(CXXFLAGS) $(INC) -o $@ $<

test: $(TESTS)
	@for t in $(TESTS); do echo "== $$t =="; ./$$t || exit 1; done

clean:
	rm -f $(TESTS)
