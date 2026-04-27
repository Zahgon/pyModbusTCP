""" pyModbusTCP Server """

import logging
import socket
import struct
from socketserver import BaseRequestHandler, ThreadingTCPServer
from threading import Event, Lock, Thread
from warnings import warn

from .constants import (ENCAPSULATED_INTERFACE_TRANSPORT, EXP_DATA_ADDRESS,
                        EXP_DATA_VALUE, EXP_ILLEGAL_FUNCTION, EXP_NONE,
                        MAX_PDU_SIZE, MEI_TYPE_READ_DEVICE_ID, READ_COILS,
                        READ_DISCRETE_INPUTS, READ_HOLDING_REGISTERS,
                        READ_INPUT_REGISTERS, WRITE_MULTIPLE_COILS,
                        WRITE_MULTIPLE_REGISTERS,
                        WRITE_READ_MULTIPLE_REGISTERS, WRITE_SINGLE_COIL,
                        WRITE_SINGLE_REGISTER)
from .utils import set_bit, test_bit

# add a logger for pyModbusTCP.server
logger = logging.getLogger(__name__)


class DataBank:
    """ Data space class with thread safe access functions """

    _DEPR_MSG = 'This class method is deprecated. Use DataBank instance method instead: '

    @classmethod
    def get_bits(cls, *_args, **_kwargs):
        pass

    @classmethod
    def set_bits(cls, *_args, **_kwargs):
        pass

    @classmethod
    def get_words(cls, *_args, **_kwargs):
        pass

    @classmethod
    def set_words(cls, *_args, **_kwargs):
        pass

    def __init__(self, coils_size=0x10000, coils_default_value=False,
                 d_inputs_size=0x10000, d_inputs_default_value=False,
                 h_regs_size=0x10000, h_regs_default_value=0,
                 i_regs_size=0x10000, i_regs_default_value=0,
                 virtual_mode=False):
        """Constructor

        Modbus server data bank constructor.

        :param coils_size: Number of coils to allocate (default is 65536)
        :type coils_size: int
        :param coils_default_value: Coils default value at startup (default is False)
        :type coils_default_value: bool
        :param d_inputs_size: Number of discrete inputs to allocate (default is 65536)
        :type d_inputs_size: int
        :param d_inputs_default_value: Discrete inputs default value at startup (default is False)
        :type d_inputs_default_value: bool
        :param h_regs_size: Number of holding registers to allocate (default is 65536)
        :type h_regs_size: int
        :param h_regs_default_value: Holding registers default value at startup (default is 0)
        :type h_regs_default_value: int
        :param i_regs_size: Number of input registers to allocate (default is 65536)
        :type i_regs_size: int
        :param i_regs_default_value: Input registers default value at startup (default is 0)
        :type i_regs_default_value: int
        :param virtual_mode: Disallow all modbus data space to work with virtual values (default is False)
        :type virtual_mode: bool
        """
        pass

    def __repr__(self):
        pass

    def get_coils(self, address, number=1, srv_info=None):
        """Read data on server coils space

        :param address: start address
        :type address: int
        :param number: number of bits (optional)
        :type number: int
        :param srv_info: some server info (must be set by server only)
        :type srv_info: ModbusServer.ServerInfo
        :returns: list of bool or None if error
        :rtype: list or None
        """
        pass

    def set_coils(self, address, bit_list, srv_info=None):
        """Write data to server coils space

        :param address: start address
        :type address: int
        :param bit_list: a list of bool to write
        :type bit_list: list
        :param srv_info: some server info (must be set by server only)
        :type srv_info: ModbusServerInfo
        :returns: True if success or None if error
        :rtype: bool or None
        :raises ValueError: if bit_list members cannot be converted to bool
        """
        pass

    def get_discrete_inputs(self, address, number=1, srv_info=None):
        """Read data on server discrete inputs space

        :param address: start address
        :type address: int
        :param number: number of bits (optional)
        :type number: int
        :param srv_info: some server info (must be set by server only)
        :type srv_info: ModbusServerInfo
        :returns: list of bool or None if error
        :rtype: list or None
        """
        pass

    def set_discrete_inputs(self, address, bit_list):
        """Write data to server discrete inputs space

        :param address: start address
        :type address: int
        :param bit_list: a list of bool to write
        :type bit_list: list
        :returns: True if success or None if error
        :rtype: bool or None
        :raises ValueError: if bit_list members cannot be converted to bool
        """
        pass

    def get_holding_registers(self, address, number=1, srv_info=None):
        """Read data on server holding registers space

        :param address: start address
        :type address: int
        :param number: number of words (optional)
        :type number: int
        :param srv_info: some server info (must be set by server only)
        :type srv_info: ModbusServerInfo
        :returns: list of int or None if error
        :rtype: list or None
        """
        pass

    def set_holding_registers(self, address, word_list, srv_info=None):
        """Write data to server holding registers space

        :param address: start address
        :type address: int
        :param word_list: a list of word to write
        :type word_list: list
        :param srv_info: some server info (must be set by server only)
        :type srv_info: ModbusServerInfo
        :returns: True if success or None if error
        :rtype: bool or None
        :raises ValueError: if word_list members cannot be converted to int
        """
        pass

    def get_input_registers(self, address, number=1, srv_info=None):
        """Read data on server input registers space

        :param address: start address
        :type address: int
        :param number: number of words (optional)
        :type number: int
        :param srv_info: some server info (must be set by server only)
        :type srv_info: ModbusServerInfo
        :returns: list of int or None if error
        :rtype: list or None
        """
        pass

    def set_input_registers(self, address, word_list):
        """Write data to server input registers space

        :param address: start address
        :type address: int
        :param word_list: a list of word to write
        :type word_list: list
        :returns: True if success or None if error
        :rtype: bool or None
        :raises ValueError: if word_list members cannot be converted to int
        """
        pass

    def on_coils_change(self, address, from_value, to_value, srv_info):
        """Call by server when a value change occur in coils space

        This method is provided to be overridden with user code to catch changes

        :param address: address of coil
        :type address: int
        :param from_value: coil original value
        :type from_value: bool
        :param to_value: coil next value
        :type to_value: bool
        :param srv_info: some server info
        :type srv_info: ModbusServerInfo
        """
        pass

    def on_holding_registers_change(self, address, from_value, to_value, srv_info):
        """Call by server when a value change occur in holding registers space

        This method is provided to be overridden with user code to catch changes

        :param address: address of register
        :type address: int
        :param from_value: register original value
        :type from_value: int
        :param to_value: register next value
        :type to_value: int
        :param srv_info: some server info
        :type srv_info: ModbusServerInfo
        """
        pass


class DataHandler:
    """Default data handler for ModbusServer, map server threads calls to DataBank.

    Custom handler must derive from this class.
    """

    class Return:
        def __init__(self, exp_code, data=None):
            self.exp_code = exp_code
            self.data = data

        @property
        def ok(self):
            pass

    def __init__(self, data_bank=None):
        """Constructor

        Modbus server data handler constructor.

        :param data_bank: a reference to custom DefaultDataBank
        :type data_bank: DataBank
        """
        pass

    def __repr__(self):
        pass

    def read_coils(self, address, count, srv_info):
        """Call by server for reading in coils space

        :param address: start address
        :type address: int
        :param count: number of coils
        :type count: int
        :param srv_info: some server info
        :type srv_info: ModbusServer.ServerInfo
        :rtype: Return
        """
        pass

    def write_coils(self, address, bits_l, srv_info):
        """Call by server for writing in the coils space

        :param address: start address
        :type address: int
        :param bits_l: list of boolean to write
        :type bits_l: list
        :param srv_info: some server info
        :type srv_info: ModbusServer.ServerInfo
        :rtype: Return
        """
        pass

    def read_d_inputs(self, address, count, srv_info):
        """Call by server for reading in the discrete inputs space

        :param address: start address
        :type address: int
        :param count: number of discrete inputs
        :type count: int
        :param srv_info: some server info
        :type srv_info: ModbusServer.ServerInfo
        :rtype: Return
        """
        pass

    def read_h_regs(self, address, count, srv_info):
        """Call by server for reading in the holding registers space

        :param address: start address
        :type address: int
        :param count: number of holding registers
        :type count: int
        :param srv_info: some server info
        :type srv_info: ModbusServer.ServerInfo
        :rtype: Return
        """
        pass

    def write_h_regs(self, address, words_l, srv_info):
        """Call by server for writing in the holding registers space

        :param address: start address
        :type address: int
        :param words_l: list of word value to write
        :type words_l: list
        :param srv_info: some server info
        :type srv_info: ModbusServer.ServerInfo
        :rtype: Return
        """
        pass

    def read_i_regs(self, address, count, srv_info):
        """Call by server for reading in the input registers space

        :param address: start address
        :type address: int
        :param count: number of input registers
        :type count: int
        :param srv_info: some server info
        :type srv_info: ModbusServer.ServerInfo
        :rtype: Return
        """
        pass


class DeviceIdentification:
    """ Container class for device identification objects (MEI type 0x0E) return by function 0x2B. """

    def __init__(self, vendor_name=b'', product_code=b'', major_minor_revision=b'', vendor_url=b'',
                 product_name=b'', model_name=b'', user_application_name=b'', objects_id=None):
        """
        Constructor

        :param vendor_name: VendorName mandatory object
        :type vendor_name: bytes
        :param product_code: ProductCode mandatory object
        :type product_code: bytes
        :param major_minor_revision: MajorMinorRevision mandatory object
        :type major_minor_revision: bytes
        :param vendor_url: VendorUrl regular object
        :type vendor_url: bytes
        :param product_name: ProductName regular object
        :type product_name: bytes
        :param model_name: ModelName regular object
        :type model_name: bytes
        :param user_application_name: UserApplicationName regular object
        :type user_application_name: bytes
        :param objects_id: Objects values by id as dict example: {42:b'value'} (optional)
        :type objects_id: dict
        """
        pass

    def __getitem__(self, key):
        pass

    def __setitem__(self, key, value):
        pass

    def __repr__(self):
        pass

    @property
    def vendor_name(self):
        pass

    @vendor_name.setter
    def vendor_name(self, value):
        pass

    @property
    def product_code(self):
        pass

    @product_code.setter
    def product_code(self, value):
        pass

    @property
    def major_minor_revision(self):
        pass

    @major_minor_revision.setter
    def major_minor_revision(self, value):
        pass

    @property
    def vendor_url(self):
        pass

    @vendor_url.setter
    def vendor_url(self, value):
        pass

    @property
    def product_name(self):
        pass

    @product_name.setter
    def product_name(self, value):
        pass

    @property
    def model_name(self):
        pass

    @model_name.setter
    def model_name(self, value):
        pass

    @property
    def user_application_name(self):
        pass

    @user_application_name.setter
    def user_application_name(self, value):
        pass

    def items(self, start=0x00, end=0xff):
        pass


class ModbusServer:
    """ Modbus TCP server """

    class Error(Exception):
        """ Base exception for ModbusServer related errors. """
        pass

    class NetworkError(Error):
        """ Exception raise by ModbusServer on I/O errors. """
        pass

    class DataFormatError(Error):
        """ Exception raise by ModbusServer for data format errors. """
        pass

    class ClientInfo:
        """ Container class for client information """

        def __init__(self, address='', port=0):
            self.address = address
            self.port = port

        def __repr__(self):
            pass

    class ServerInfo:
        """ Container class for server information """

        def __init__(self):
            self.client = ModbusServer.ClientInfo()
            self.recv_frame = ModbusServer.Frame()

    class SessionData:
        """ Container class for server session data. """

        def __init__(self):
            self.client = ModbusServer.ClientInfo()
            self.request = ModbusServer.Frame()
            self.response = ModbusServer.Frame()

        @property
        def srv_info(self):
            pass

        def new_request(self):
            pass

        def set_response_mbap(self):
            pass

    class Frame:
        def __init__(self):
            """ Modbus Frame container. """
            self.mbap = ModbusServer.MBAP()
            self.pdu = ModbusServer.PDU()

        @property
        def raw(self):
            pass

    class MBAP:
        """ MBAP (Modbus Application Protocol) container class. """

        def __init__(self, transaction_id=0, protocol_id=0, length=0, unit_id=0):
            # public
            self.transaction_id = transaction_id
            self.protocol_id = protocol_id
            self.length = length
            self.unit_id = unit_id

        @property
        def raw(self):
            pass

        @raw.setter
        def raw(self, value):
            # close connection if no standard 7 bytes mbap header
            pass

    class PDU:
        """ PDU (Protocol Data Unit) container class. """

        def __init__(self, raw=b''):
            """
            Constructor

            :param raw: raw PDU
            :type raw: bytes
            """
            self.raw = raw

        def __len__(self):
            pass

        @property
        def func_code(self):
            pass

        @property
        def except_code(self):
            pass

        @property
        def is_except(self):
            pass

        @property
        def is_valid(self):
            # PDU min length is 2 bytes
            pass

        def clear(self):
            pass

        def build_except(self, func_code, exp_status):
            pass

        def add_pack(self, fmt, *args):
            pass

        def unpack(self, fmt, from_byte=None, to_byte=None):
            pass

    class ModbusService(BaseRequestHandler):

        @property
        def server_running(self):
            pass

        def _send_all(self, data):
            pass

        def _recv_all(self, size):
            pass

        def setup(self):
            # set a socket timeout of 1s on blocking operations (like send/recv)
            # this avoids hang thread deletion when main server exit (see _recv_all method)
            pass

        def handle(self):
            # try/except: end current thread on ModbusServer._InternalError, OSError or socket.error
            # this also close the current TCP session associated with it
            pass

    def __init__(self, host='localhost', port=502, no_block=False, ipv6=False,
                 data_bank=None, data_hdl=None, ext_engine=None, device_id=None):
        """Constructor

        Modbus server constructor.

        :param host: hostname or IPv4/IPv6 address server address (default is 'localhost')
        :type host: str
        :param port: TCP port number (default is 502)
        :type port: int
        :param no_block: no block mode, i.e. start() will return (default is False)
        :type no_block: bool
        :param ipv6: use ipv6 stack (default is False)
        :type ipv6: bool
        :param data_bank: instance of custom data bank, if you don't want the default one (optional)
        :type data_bank: DataBank
        :param data_hdl: instance of custom data handler, if you don't want the default one (optional)
        :type data_hdl: DataHandler
        :param ext_engine: an external engine reference (ref to ext_engine(session_data)) (optional)
        :type ext_engine: callable
        :param device_id: instance of DeviceIdentification class for read device identification request (optional)
        :type device_id: DeviceIdentification
        """
        pass

    def __repr__(self):
        pass

    def _engine(self, session_data):
        """Main request processing engine.

        :type session_data: ModbusServer.SessionData
        """
        pass

    def _internal_engine(self, session_data):
        """Default internal processing engine: call default modbus func.

        :type session_data: ModbusServer.SessionData
        """
        pass

    def _read_bits(self, session_data):
        """
        Functions Read Coils (0x01) or Read Discrete Inputs (0x02).

        :param session_data: server engine data
        :type session_data: ModbusServer.SessionData
        """
        pass

    def _read_words(self, session_data):
        """
        Functions Read Holding Registers (0x03) or Read Input Registers (0x04).

        :param session_data: server engine data
        :type session_data: ModbusServer.SessionData
        """
        pass

    def _write_single_coil(self, session_data):
        """
        Function Write Single Coil (0x05).

        :param session_data: server engine data
        :type session_data: ModbusServer.SessionData
        """
        pass

    def _write_single_register(self, session_data):
        """
        Functions Write Single Register (0x06).

        :param session_data: server engine data
        :type session_data: ModbusServer.SessionData
        """
        pass

    def _write_multiple_coils(self, session_data):
        """
        Function Write Multiple Coils (0x0F).

        :param session_data: server engine data
        :type session_data: ModbusServer.SessionData
        """
        pass

    def _write_multiple_registers(self, session_data):
        """
        Function Write Multiple Registers (0x10).

        :param session_data: server engine data
        :type session_data: ModbusServer.SessionData
        """
        pass

    def _write_read_multiple_registers(self, session_data):
        """
        Function Write Read Multiple Registers (0x17).

        :param session_data: server engine data
        :type session_data: ModbusServer.SessionData
        """
        pass

    def _encapsulated_interface_transport(self, session_data):
        """
        Modbus Encapsulated Interface transport (MEI) endpoint (0x2B).

        :param session_data: server engine data
        :type session_data: ModbusServer.SessionData
        """
        pass

    def start(self):
        """Start the server.

        This function will block (or not if no_block flag is set).
        """
        pass

    def stop(self):
        """Stop the server."""
        pass

    @property
    def is_run(self):
        """Return True if server running.

        """
        pass

    def _serve(self):
        pass
