from http_probe import summarize, check
from unittest.mock import patch, MagicMock
assert summarize([{'up': True}, {'up': False}]) == 50.0
response = MagicMock()
response.__enter__.return_value.status = 200
with patch('urllib.request.urlopen', return_value=response):
    assert check('https://example.org')['up']
print('2 checks passed')
