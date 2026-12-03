# Author: Marco Simoes
# Adapted from Java's implementation of Rui Pedro Paiva
# Teoria da Informacao, LEI, 2022

import os
import sys
from huffmantree import HuffmanTree

class GZIPHeader:
	# class for reading and storing GZIP header fields

	ID1 = ID2 = CM = FLG = XFL = OS = 0
	MTIME = []
	lenMTIME = 4
	mTime = 0

	# bits 0, 1, 2, 3 and 4, respectively (remaining 3 bits: reserved)
	FLG_FTEXT = FLG_FHCRC = FLG_FEXTRA = FLG_FNAME = FLG_FCOMMENT = 0

	# FLG_FTEXT --> ignored (usually 0)
	# if FLG_FEXTRA == 1
	XLEN, extraField = [], []
	lenXLEN = 2

	# if FLG_FNAME == 1
	fName = ''  # ends when a byte with value 0 is read

	# if FLG_FCOMMENT == 1
	fComment = ''   # ends when a byte with value 0 is read

	# if FLG_HCRC == 1
	HCRC = []

	def read(self, f):
		# reads and processes the Huffman header from file, returns 0 if no error, -1 otherwise

		# ID 1 and 2: fixed values
		self.ID1 = f.read(1)[0]
		if self.ID1 != 0x1f: return -1 # error in the header

		self.ID2 = f.read(1)[0]
		if self.ID2 != 0x8b: return -1 # error in the header

		# CM - Compression Method: must be the value 8 for deflate
		self.CM = f.read(1)[0]
		if self.CM != 0x08: return -1 # error in the header

		# Flags
		self.FLG = f.read(1)[0]

		# MTIME
		self.MTIME = [0]*self.lenMTIME
		self.mTime = 0
		for i in range(self.lenMTIME):
			self.MTIME[i] = f.read(1)[0]
			self.mTime += self.MTIME[i] << (8 * i)

		# XFL (not processed...)
		self.XFL = f.read(1)[0]

		# OS (not processed...)
		self.OS = f.read(1)[0]

		# --- Check Flags
		self.FLG_FTEXT = self.FLG & 0x01
		self.FLG_FHCRC = (self.FLG & 0x02) >> 1
		self.FLG_FEXTRA = (self.FLG & 0x04) >> 2
		self.FLG_FNAME = (self.FLG & 0x08) >> 3
		self.FLG_FCOMMENT = (self.FLG & 0x10) >> 4

		# FLG_EXTRA
		if self.FLG_FEXTRA == 1:
			# read 2 bytes XLEN + XLEN bytes de extra field
			# 1st byte: LSB, 2nd: MSB
			self.XLEN = [0]*self.lenXLEN
			self.XLEN[0] = f.read(1)[0]
			self.XLEN[1] = f.read(1)[0]
			self.xlen = (self.XLEN[1] << 8) + self.XLEN[0]

			# read extraField and ignore its values
			self.extraField = f.read(self.xlen)

		def read_str_until_0(f):
			s = ''
			while True:
				c = f.read(1)[0]
				if c == 0:
					return s
				s += chr(c)

		# FLG_FNAME
		if self.FLG_FNAME == 1:
			self.fName = read_str_until_0(f)

		# FLG_FCOMMENT
		if self.FLG_FCOMMENT == 1:
			self.fComment = read_str_until_0(f)

		# FLG_FHCRC (not processed...)
		if self.FLG_FHCRC == 1:
			self.HCRC = f.read(2)

		return 0

class GZIP:
	# class for GZIP decompressing file (if compressed with deflate)

	gzh = None
	gzFile = ''
	fileSize = origFileSize = -1
	numBlocks = 0
	f = None


	bits_buffer = 0
	available_bits = 0


	def __init__(self, filename):
		self.gzFile = filename
		self.f = open(filename, 'rb')
		self.f.seek(0,2)
		self.fileSize = self.f.tell()
		self.f.seek(0)




	def decompress(self,prints=False):
		# main function for decompressing the gzip file with deflate algorithm

		numBlocks = 0

		# get original file size: size of file before compression
		origFileSize = self.getOrigFileSize()
		print('Original file size: %d bytes' % origFileSize)

		# read GZIP header
		error = self.getHeader()
		if error != 0:
			print('Invalid GZIP header format!')
			return

		# show filename read from GZIP header5
		print('Filename: %s' % self.gzh.fName)


		# main loop - decode block by block
		# ponytail: whole output kept in memory; keep only the last 32 KiB if files get large
		output = bytearray()
		BFINAL = 0
		while not BFINAL == 1:

			BFINAL = self.readBits(1)

			BTYPE = self.readBits(2)
			if BTYPE != 2:
				raise ValueError('Block %d not coded with Huffman Dynamic coding' % (numBlocks+1))

			#ex1
			# read HLIT, HDIST and HCLEN
			# read HLIT, HDIST and HCLEN
			HLIT = self.readBits(5) + 257
			HDIST = self.readBits(5) + 1
			HCLEN = self.readBits(4) + 4

			if prints:
				print('\nBlock %d: HLIT=%d, HDIST=%d, HCLEN=%d' % (numBlocks+1, HLIT, HDIST, HCLEN))

			#ex2
			# read code lengths for code length alphabet (HCLEN)
			# read code lengths for code length alphabet (HCLEN)
			codeLenAlphabet = [0]*19
			codeLenPosOrder = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15]

			for i in range(HCLEN):
				codeLenAlphabet[codeLenPosOrder[i]] = self.readBits(3)

			if prints:
				print('\ncodeLenAlphabet: ', codeLenAlphabet)

			#ex3
			# Crie  um  método  que  converta  os  comprimentos  dos  códigos  da  alínea
			# anterior  em  códigos  de  Huffman  do  “alfabeto  de  comprimentos  de
			# códigos”
			hftHCLEN = self.buildTree(self.ex3(codeLenAlphabet))

			#ex4
			# Crie um método que leia e armazene num array os HLIT + 257
			# comprimentos dos códigos referentes ao alfabeto de
			# literais/comprimentos,  codificados  segundo  o  código  de  Huffman  de
			# comprimentos de códigos (ver Doc5):
			# ▪ Recorra  às  funções  do  ficheiro  huffmantree.py,  nomeadamente  às
			# funções de pesquisa de códigos de forma sequencial (i.e., bit a bit);
			# Tenha em atenção que  alguns códigos requerem a leitura de alguns
			# bits extra (nomeadamente os índices 16, 17 e 18 do alfabeto);
			#ex5
			# Crie um método que leia e armazene num array os HDIST + 1
			# comprimentos de código referentes ao alfabeto de
			# literais/comprimentos,  codificados  segundo  o  código  de  Huffman  de
			# comprimentos de códigos (ver Doc5):
			# ▪ Recorra  às  funções  do  ficheiro  huffmantree.py,  nomeadamente  às
			# funções de pesquisa de códigos de forma sequencial (i.e., bit a bit);
			# ▪ Tenha em atenção que  alguns códigos requerem a leitura de alguns
			# bits extra (nomeadamente os índices 16, 17 e 18 do alfabeto);
			# Os dois alfabetos formam uma unica sequencia: uma repeticao
			# (16, 17, 18) pode comecar num e acabar no outro
			lengths = self.ex4(hftHCLEN, HLIT + HDIST)
			litlenHLIT, litlenHDIST = lengths[:HLIT], lengths[HLIT:]

			if prints:
				print('\nlitlenHLIT: ', litlenHLIT)
				print('\nlitlenHDIST: ', litlenHDIST)

			#ex6
			# Usando o método do ponto 3), determine os códigos de Huffman
			# referentes  aos  dois  alfabetos  (literais  /  comprimentos  e  distâncias)  e
			# armazene-os num array (ver Doc5).
			hftHLIT = self.buildTree(self.ex3(litlenHLIT))
			hftHDIST = self.buildTree(self.ex3(litlenHDIST))

			#ex7
			# Crie as funções necessárias à descompactação dos dados comprimidos,
			# com  base  nos  códigos  de  Huffman  e  no  algoritmo  LZ77  (ver  Doc1  e
			# Doc2).
			# ▪ Recorra funções do ficheiro huffmantree.py, nomeadamente às
			# funções de pesquisa de códigos de forma sequencial (i.e., bit a bit);
			# ▪ Tenha em atenção que  alguns códigos requerem a leitura de alguns
			# bits extra (por exemplo os índices 265 a 285 no alfabeto de
			# literais/comprimentos ou os índices 4 a 29 no alfabeto de distâncias);
			self.ex7(hftHLIT, hftHDIST, output)

			# update number of blocks read
			numBlocks += 1

		# close file
		self.f.close()

			#ex8
			# Grave  os  dados  descompactados  num  ficheiro  com  o nome  original
			# (consulte  a  estruturagzipHeader,  nomeadamente  o  campo fNameeanalize
			# a função getHeaderdo ficheiro gzip.cpp).
		# basename: o nome vem do ficheiro comprimido, nao pode escolher a pasta
		name = os.path.basename(self.gzh.fName) or os.path.basename(self.gzFile) + '.out'
		if os.path.abspath(name) == os.path.abspath(self.gzFile):
			name += '.out'
		if len(output) % 2**32 != origFileSize:
			raise ValueError('Decompressed size does not match the size stored in the file')
		with open(name, 'wb') as out:
			out.write(output)

		print("End: %d block(s) analyzed, %d bytes written to %s" % (numBlocks, len(output), name))
		return bytes(output)

	def getOrigFileSize(self):
		# reads file size of original file (before compression) - ISIZE

		# saves current position of file pointer
		fp = self.f.tell()

		# jumps to end-4 position
		self.f.seek(self.fileSize-4)

		# reads the last 4 bytes (LITTLE ENDIAN)
		sz = 0
		for i in range(4):
			sz += self.f.read(1)[0] << (8*i)

		# restores file pointer to its original position
		self.f.seek(fp)

		return sz



	def getHeader(self):
		# reads GZIP header

		self.gzh = GZIPHeader()
		header_error = self.gzh.read(self.f)
		return header_error


	def readBits(self, n, keep=False):
		# reads n bits from bits_buffer. if keep = True, leaves bits in the buffer for future accesses

		while n > self.available_bits:
			self.bits_buffer = self.f.read(1)[0] << self.available_bits | self.bits_buffer
			self.available_bits += 8

		mask = (2**n)-1
		value = self.bits_buffer & mask

		if not keep:
			self.bits_buffer >>= n
			self.available_bits -= n

		return value


	def ex3(self, lengths):
		# converte comprimentos em codigos de Huffman canonicos: {simbolo: codigo}
		maxLen = max(lengths)
		blcount = [0]*(maxLen+1)
		for length in lengths:
			if length:
				blcount[length] += 1

		nextcode = [0]*(maxLen+1)
		code = 0
		for bits in range(1, maxLen+1):
			code = (code + blcount[bits-1]) << 1
			nextcode[bits] = code

		huffmancodes = {}
		for symbol, length in enumerate(lengths):
			if length:
				huffmancodes[symbol] = format(nextcode[length], '0%db' % length)
				nextcode[length] += 1

		return huffmancodes

	def buildTree(self, huffmancodes):
		hft = HuffmanTree()
		for symbol, code in huffmancodes.items():
			hft.addNode(code, symbol)
		return hft

	def decodeSymbol(self, hft):
		# pesquisa bit a bit ate chegar a uma folha
		hft.resetCurNode()
		pos = -2
		while pos == -2:
			pos = hft.nextNode(str(self.readBits(1)))
		if pos < 0:
			raise ValueError('Invalid Huffman code in compressed data')
		return pos

	def ex4(self, hft, count):
		lengths = []
		while len(lengths) < count:
			symbol = self.decodeSymbol(hft)
			if symbol < 16:
				lengths.append(symbol)
			elif symbol == 16:
				lengths += [lengths[-1]] * (3 + self.readBits(2))
			elif symbol == 17:
				lengths += [0] * (3 + self.readBits(3))
			else:
				lengths += [0] * (11 + self.readBits(7))

		return lengths

	def ex7(self, hftHLIT, hftHDIST, output):
		# descompacta um bloco (LZ77 + Huffman) para o fim de output
		while True:
			symbol = self.decodeSymbol(hftHLIT)
			if symbol < 256:
				output.append(symbol)
				continue
			if symbol == 256:
				return

			# comprimento (RFC 1951, 3.2.5)
			if symbol < 265:
				length = symbol - 254
			elif symbol == 285:
				length = 258
			else:
				extra = (symbol - 261) // 4
				length = ((4 + (symbol - 265) % 4) << extra) + 3 + self.readBits(extra)

			# distancia
			code = self.decodeSymbol(hftHDIST)
			if code < 4:
				distance = code + 1
			else:
				extra = code // 2 - 1
				distance = ((2 + code % 2) << extra) + 1 + self.readBits(extra)

			start = len(output) - distance
			if start < 0:
				raise ValueError('Back-reference points before the start of the data')
			for i in range(length):  # byte a byte: a copia pode sobrepor-se a si propria
				output.append(output[start + i])

if __name__ == '__main__':

	# gets filename from command line if provided, else looks for default file
	fileName = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'FAQ.txt.gz')
	args = [a for a in sys.argv[1:] if a != '-v']
	if args:
		fileName = args[0]

	# decompress file
	gz = GZIP(fileName)
	gz.decompress(prints='-v' in sys.argv)
