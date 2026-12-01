import unittest
from unittest.mock import patch

from crawl_nonpromosi import PublicCrawler


class RobotsTest(unittest.TestCase):
    @patch('crawl_nonpromosi.socket.getaddrinfo')
    def test_wildcard_rule_and_more_specific_allow(self, resolve):
        resolve.return_value = [(None, None, None, None, ('8.8.8.8', 443))]
        crawler = PublicCrawler()
        robots = (b'User-agent: ResearchContentAudit\n'
                  b'Disallow: /3/*\nAllow: /3/library/urllib.robotparser.html$\n')
        with patch.object(crawler, 'request', side_effect=[(robots, 'text/plain', None),
                                                          (b'ok', 'text/html', None)]) as request:
            with self.assertRaisesRegex(ValueError, 'robots_melarang'):
                crawler.fetch('https://docs.python.org/3/library/urllib.request.html')
            self.assertEqual(request.call_count, 1)
            result = crawler.fetch('https://docs.python.org/3/library/urllib.robotparser.html')
            self.assertEqual(result[0], b'ok')

    @patch('crawl_nonpromosi.socket.getaddrinfo')
    def test_request_rate_in_seconds_without_unit(self, resolve):
        resolve.return_value = [(None, None, None, None, ('8.8.8.8', 443))]
        crawler = PublicCrawler()
        robots = b'User-agent: *\nRequest-rate: 2/20\n'
        with patch.object(crawler, 'request', side_effect=[(robots, 'text/plain', None),
                                                          (b'ok', 'text/html', None)]) as request:
            url = 'https://docs.python.org/3/library/urllib.robotparser.html'
            crawler.fetch(url)
            request.assert_called_with(url, 10)


if __name__ == '__main__':
    unittest.main()
