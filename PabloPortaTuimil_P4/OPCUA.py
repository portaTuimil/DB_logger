import opcua
class OPC_UA:
    BOOL = opcua.ua.VariantType.Boolean
    UINT8 = opcua.ua.VariantType.Byte
    INT8 = opcua.ua.VariantType.SByte
    UINT16 = opcua.ua.VariantType.UInt16
    INT16 = opcua.ua.VariantType.Int16
    UINT32 = opcua.ua.VariantType.UInt32
    INT32 = opcua.ua.VariantType.Int32
    UINT64 = opcua.ua.VariantType.UInt64
    INT64 = opcua.ua.VariantType.UInt64
    FLOAT = opcua.ua.VariantType.Float
    DOUBLE = opcua.ua.VariantType.Double
    STRING = opcua.ua.VariantType.String
    DATETIME = opcua.ua.VariantType.DateTime

    def __init__(self, url_conexion_servidor):
       self.tags = {}
       self.cliente = opcua.Client(url_conexion_servidor)
       self.cliente.connect()

    def registraTag(self,nombre,tipo):
        self.tags[nombre] = {
            "tag": self.cliente.get_node("ns=2;s="+nombre),
            "tipo": tipo,
        }

    def leeTag(self,nombre):
        return self.tags[nombre]["tag"].get_value()

    def escribeTag(self,nombre,valor):
        dato = opcua.ua.DataValue(opcua.ua.Variant(valor,self.tags[nombre]["tipo"]))
        self.tags[nombre]["tag"].set_value(dato)

    def desconecta(self):
        self.cliente.disconnect()