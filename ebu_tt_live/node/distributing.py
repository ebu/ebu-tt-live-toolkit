import logging

from ebu_tt_live.documents import EBUTT3Document

from .base import AbstractCombinedNode

log = logging.getLogger(__name__)


class DistributingNode(AbstractCombinedNode):

    _reference_clock = None
    _expects = EBUTT3Document
    _provides = bytes

    def __init__(
            self,
            node_id,
            producer_carriage=None,
            consumer_carriage=None,
            **kwargs):
        super().__init__(
            node_id=node_id,
            consumer_carriage=consumer_carriage,
            producer_carriage=producer_carriage,
            **kwargs
        )

    def process_document(self, document, raw_xml=None, **kwargs):
        if self.is_document(document):
            if self.check_if_document_seen(document) is True:
                if raw_xml is not None:
                    data = raw_xml
                else:
                    data = document.get_xml()

                kwargs.update({
                    'sequence_identifier': document.sequence_identifier,
                    'sequence_number': document.sequence_number,
                    'time_base': document.time_base,
                    'availability_time': document.availability_time,
                    'clock_mode': document.clock_mode
                })
                self.producer_carriage.emit_data(
                    data=data,
                    **kwargs
                )
            else:
                log.warning(
                    f'Ignoring duplicate document: '
                    f'{document.sequence_identifier}__'
                    f'{document.sequence_number}'
                )
        else:
            kwargs.update({
                'sequence_identifier': document.sequence_identifier,
                'availability_time': document.availability_time
            })
            self.producer_carriage.emit_data(
                data=document.get_xml(),
                **kwargs
            )
