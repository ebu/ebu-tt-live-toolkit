import logging
from xml.dom import minidom

from ebu_tt_live import bindings

from .base import SubtitleDocument

log = logging.getLogger(__name__)
document_logger = logging.getLogger('document_logger')


class EBUTTDDocument(SubtitleDocument):

    _implicit_ns = False

    def __init__(self, lang):
        self._ebuttd_content = bindings.ttd(
            timeBase='media',
            head=bindings.d_head_type(
                styling=bindings.d_styling_type.create_default_value(),
                layout=bindings.d_layout_type.create_default_value()
            ),
            lang=lang
        )

    def set_implicit_ns(self, value):
        if not isinstance(value, bool):
            raise ValueError()
        self._implicit_ns = value

    def validate(self):
        self._ebuttd_content.validateBinding()

    @classmethod
    def create_from_xml(cls, xml):
        # NOTE: This is a workaround to make the bindings accept separate root element identities
        # for the same name. tt comes in but we rename it to ttd to make the xsd validate.
        xml_dom = minidom.parseString(xml)  # TODO: Fix to take bytes
        assert xml_dom.documentElement is not None
        if xml_dom.documentElement.tagName == 'tt':
            xml_dom.documentElement.tagName = 'ttd'
        instance = cls.create_from_raw_binding(
            binding=bindings.CreateFromDOM(
                xml_dom
            )
        )
        return instance

    @classmethod
    def create_from_raw_binding(cls, binding):
        instance = cls.__new__(cls)
        instance._ebuttd_content = binding
        return instance

    def _get_bds(self):
        if self._implicit_ns:
            return bindings.BindingDOMSupport(
                namespace_prefix_map=bindings.namespace_prefix_map,
                default_namespace=bindings.Namespace
            )
        else:
            return bindings.BindingDOMSupport(
                namespace_prefix_map=bindings.namespace_prefix_map
            )

    def get_xml(self):
        return self._ebuttd_content.toxml(
            encoding='utf-8',
            bds=self._get_bds()
        )

    def get_dom(self):
        return self._ebuttd_content.toDOM(
            bds=self._get_bds()
        )
