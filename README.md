# DEFLATE decompressor

Decompresses `.gz` files whose blocks use dynamic Huffman coding, in plain Python. Coursework for Information Theory (Teoria da Informação), practical assignment 2. The assignment (in Portuguese) is [docs/Doc6 - TP2.pdf](docs/Doc6%20-%20TP2.pdf).

The skeleton (GZIP header reading and `huffmantree.py`) was provided by the course (Marco Simões, adapted from Rui Pedro Paiva).

## Run

Python 3, no dependencies.

```bash
python src/main.py                 # decompresses src/FAQ.txt.gz
python src/main.py file.gz         # any other file
python src/main.py file.gz -v      # also prints the code length tables
```

The output is written to the current directory, under the original file name stored in the `.gz` header.

## Test

```bash
python src/test_main.py
```

It compares the output with Python's `gzip` module, for the sample file and for a larger generated one with several blocks.

## Assignment steps

| Step | Where |
| --- | --- |
| 1. Read `HLIT`, `HDIST`, `HCLEN` | `decompress` |
| 2. Read the code length alphabet lengths | `decompress` |
| 3. Lengths to canonical Huffman codes | `ex3` |
| 4 and 5. Read the literal/length and distance code lengths | `ex4` |
| 6. Build both Huffman trees | `ex3`, `buildTree` |
| 7. Decode the data (Huffman and LZ77) | `ex7` |
| 8. Write the original file | `decompress` |

## Limits

- Stored and fixed Huffman blocks are rejected, as the assignment covers only dynamic ones. Very small files are usually compressed with fixed blocks.
- Only the first member of a multi-member `.gz` file is read, and the CRC is not checked (the size is).
