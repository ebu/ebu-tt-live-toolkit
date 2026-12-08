from unittest import TestCase

from ebu_tt_live.examples import get_example_data


class TestGetExampleData(TestCase):
    """
    The default SimpleProducer (show_time=False) loads its subtitle text
    with get_example_data('simple_producer.txt'). The file lives in the
    ebu_tt_live.examples package, not in the top-level package.
    """

    def test_simple_producer_text_is_found(self):
        text = get_example_data('simple_producer.txt')
        self.assertIsInstance(text, str)
        self.assertGreater(len(text), 0)

    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            get_example_data('does_not_exist.txt')
