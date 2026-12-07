from unittest.mock import MagicMock

from pytest_bdd import given, scenarios, then, when

from ebu_tt_live.carriage.interface import IProducerCarriage
from ebu_tt_live.documents import EBUTT3Document
from ebu_tt_live.node.delay import BufferDelayNode
from ebu_tt_live.node.distributing import DistributingNode
from testing.utils import compare_xml

scenarios('features/nodes/passive_nodes_shall_not_modify_document.feature')


@given('a distributing node', target_fixture='distributing_node')
def distributing_node():
    reference_clock = MagicMock()
    prod_carriage = MagicMock(spec=IProducerCarriage)
    prod_carriage.expects.return_value = bytes
    node = DistributingNode(
        'test_distributing',
        producer_carriage=prod_carriage,
        reference_clock=reference_clock
    )
    return node


@given('a buffer delay node', target_fixture='buffer_delay_node')
def buffer_delay_node():
    # reference_clock = MagicMock()
    prod_carriage = MagicMock(spec=IProducerCarriage)
    prod_carriage.expects.return_value = bytes
    node = BufferDelayNode(
        'test_buffer_delay',
        producer_carriage=prod_carriage,
        fixed_delay=5.0
    )
    return node


@when('it delays the document')
def when_delays_document(buffer_delay_node, test_context, template_file):
    xml_file = template_file.render()
    test_context['document'] = xml_file
    buffer_delay_node.process_document(xml_file)


@then('the delayed document is identical to the received one')
def then_delayed_document_identical(buffer_delay_node, test_context):
    prod_carriage = buffer_delay_node.producer_carriage
    assert prod_carriage.emit_data.call_count == 1
    assert compare_xml(  # kwargs call differs from positional call
        test_context['document'],
        prod_carriage.emit_data.call_args[1]['data'])


@when('it processes the document')
def when_processes_document(distributing_node, test_context, template_file):
    xml_file = template_file.render()
    test_context['document'] = xml_file
    distributing_node.process_document(
        EBUTT3Document.create_from_xml(xml_file),
        raw_xml=xml_file)


@then('the emitted document is identical to the received one')
def then_emitted_document_identical(distributing_node, test_context):
    prod_carriage = distributing_node.producer_carriage
    assert prod_carriage.emit_data.call_count == 1
    assert compare_xml(
        test_context['document'],
        prod_carriage.emit_data.call_args[1]['data'])
