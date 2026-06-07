CC = gcc
CFLAGS = -O3 -march=native -Wall -Wextra

TARGET = mmul_bench
SRC = main.c

all: $(TARGET)

$(TARGET): $(SRC)
	$(CC) $(CFLAGS) $(SRC) -o $(TARGET)

clean:
	rm -f $(TARGET)

.PHONY: all clean
