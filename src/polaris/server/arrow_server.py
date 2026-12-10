from pyarrow.flight import FlightServerBase


class PolarisFlightServer(FlightServerBase):
    def __init__(self, location):
        super().__init__(location)
        self.location = location

    def get_flight_info(self, context, descriptor):
        pass

    def get_flight(self, context, descriptor):
        pass

    def do_get(self, context, ticket):
        pass

    def do_put(self, context, descriptor, MetadataRecordBatchReader_reader,
        FlightMetadataWriter_writer):
        pass