import logging
import weakref
from abc import abstractmethod
from typing import ClassVar

from ebu_tt_live.utils import (
    AbstractStaticMember,
    AutoRegisteringABCMeta,
    validate_types_only,
)

log = logging.getLogger(__name__)

# Interfaces
# ==========


class IDocumentDataAdapter(metaclass=AutoRegisteringABCMeta):
    """
    This adapter is used to do various conversions on the payload between the
    carriage and the node
    """

    __impl_registry: ClassVar = {}
    _expects = AbstractStaticMember(validate_types_only)
    _provides = AbstractStaticMember(validate_types_only)

    @classmethod
    def auto_register_impl(cls, impl_class):
        impl_expects = impl_class.expects()
        provides_map = cls.__impl_registry.setdefault(
            impl_expects, weakref.WeakValueDictionary())
        impl_provides = impl_class.provides()
        if impl_provides in provides_map:
            log.warning(
                f'({impl_expects} -> {impl_provides}) adapter already '
                f'registered: {provides_map[impl_provides]}. '
                f'Ignoring: {impl_class} '
            )
        else:
            log.debug(
                f'Registering ({impl_expects} -> {impl_provides}) adapter: '
                f'{impl_class}'
            )
            provides_map[impl_provides] = impl_class

    @classmethod
    def get_registered_impl(cls, expects, provides):
        impl_class = cls.__impl_registry.get(expects, {}).get(provides, None)
        if impl_class is None:
            raise ValueError(f'No adapter found for: {expects} -> {provides}')
        return impl_class

    @classmethod
    def expects(cls):
        """
        Data type expected
        :return:
        """
        if isinstance(cls._expects, AbstractStaticMember):
            raise TypeError(
                'Classmethod relies on abstract property: \'_expects\'')
        return cls._expects

    @classmethod
    def provides(cls):
        """
        Data type provided
        :return:
        """
        if isinstance(cls._provides, AbstractStaticMember):
            raise TypeError(
                'Classmethod relies on abstract property: \'_provides\'')
        return cls._provides

    @abstractmethod
    def convert_data(self, data, **kwargs):
        """
        Subclasses must implement this method
        :param data:
        :param kwargs: Extra parameters
        :return:
        """
        raise NotImplementedError()


class INodeCarriageAdapter(metaclass=AutoRegisteringABCMeta):
    """
    This adapter wraps the DocumentDataAdapter conversion logic and shows a
    dual interface. It responsibility is to facilitate direct communication
    between incompatible carriage mechanisms and processing nodes.
    This is a tricky business because this class does not have a hardcoded
    expects-provides interface contract.
    It works it out as it goes forward from the parameters.
    """

    @property
    @abstractmethod
    def data_adapters(self):
        """
        Data conversion adapters
        :return: list of DocumentDataAdapter instances
        """

    @abstractmethod
    def convert_data(self, data, **kwargs):
        """
        This executes a conversion by looping through the data adapters.
        :param data: Input data format
        :param kwargs: Extra parameters
        :return: Output data format
        """
