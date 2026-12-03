# Run with: python src/test_main.py
import gzip, io, os, random, tempfile
from main import GZIP

here = os.path.dirname(os.path.abspath(__file__))


def check(path):
	with gzip.open(path) as f:
		expected = f.read()
	assert GZIP(path).decompress() == expected, path


with tempfile.TemporaryDirectory() as tmp:
	os.chdir(tmp)
	check(os.path.join(here, 'FAQ.txt.gz'))

	# several dynamic blocks, long matches and references across blocks
	random.seed(1)
	words = [bytes(random.choices(b'abcdefghijklmnop', k=random.randint(1, 12))) for _ in range(4000)]
	data = b' '.join(random.choices(words, k=120000)) + b'z' * 5000
	buffer = io.BytesIO()
	with gzip.GzipFile(filename='big.txt', mode='wb', fileobj=buffer) as f:
		f.write(data)
	with open('big.gz', 'wb') as f:
		f.write(buffer.getvalue())
	check(os.path.abspath('big.gz'))
	with open('big.txt', 'rb') as f:
		assert f.read() == data
	os.chdir(here)

print('OK')
