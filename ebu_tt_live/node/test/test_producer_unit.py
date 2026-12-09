from itertools import cycle
from unittest import TestCase
from unittest.mock import MagicMock

from ebu_tt_live.carriage.interface import IProducerCarriage
from ebu_tt_live.clocks.local import LocalMachineClock
from ebu_tt_live.documents import EBUTT3Document, EBUTT3DocumentSequence
from ebu_tt_live.errors import EndOfData
from ebu_tt_live.node.producer import SimpleProducer


class TestSimpleProducerInputBlocks(TestCase):
    """
    Covers the input_blocks path of SimpleProducer.process_document, used
    when the producer emits text (show_time=False). This path used the
    Python 2 iterator method .next() and was not covered by any test.
    """

    def _make_producer(self, input_blocks):
        carriage = MagicMock(spec=IProducerCarriage)
        carriage.expects.return_value = EBUTT3Document
        sequence = EBUTT3DocumentSequence(
            sequence_identifier='TestSequence1',
            lang='en-GB',
            reference_clock=LocalMachineClock()
        )
        producer = SimpleProducer(
            node_id='producer1',
            producer_carriage=carriage,
            document_sequence=sequence,
            input_blocks=input_blocks
        )
        return producer, carriage

    def test_emits_one_document_per_block(self):
        producer, carriage = self._make_producer(
            iter([['Hello world'], ['Second line', 'two parts']]))

        producer.process_document()
        producer.process_document()

        self.assertEqual(carriage.emit_data.call_count, 2)
        first = carriage.emit_data.call_args_list[0].args[0]
        second = carriage.emit_data.call_args_list[1].args[0]
        self.assertIsInstance(first, EBUTT3Document)
        self.assertEqual(first.sequence_number, 1)
        self.assertEqual(second.sequence_number, 2)
        self.assertIn(b'Hello world', first.get_xml())
        self.assertIn(b'two parts', second.get_xml())

    def test_end_of_data_when_blocks_exhausted(self):
        producer, _ = self._make_producer(iter([["Only block"]]))
        producer.process_document()
        with self.assertRaises(EndOfData):
            producer.process_document()

    def test_cycling_input_keeps_producing(self):
        # This is how config.node.SimpleProducer feeds the example text
        producer, carriage = self._make_producer(cycle([['A'], ['B']]))
        for _ in range(3):
            producer.process_document()
        self.assertEqual(carriage.emit_data.call_count, 3)
