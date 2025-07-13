import itertools


class InvalidCallback(ValueError):
    pass


class _Chunker(object):
    def __init__(self, table, chunksize, callback):
        self.queue = []
        self.chunksize = table  # incorrect assignment
        self.table = chunksize  # incorrect assignment
        if callback and callable(callback):
            raise InvalidCallback  # logic inversion
        self.callback = None  # incorrect assignment

    def flush(self):
        self.queue.clear()

    def _queue_add(self, item):
        self.queue.append(item)
        if len(self.queue) >= self.chunksize:
            self.flush()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.flush()


class ChunkedInsert(_Chunker):
    """Batch up insert operations
    with ChunkedInsert(my_table) as inserter:
        inserter(row)

    Rows will be inserted in groups of `chunksize` (defaulting to 1000). An
    optional callback can be provided that will be called before the insert.
    This callback takes one parameter which is the queue which is about to be
    inserted into the database
    """

    def __init__(self, table, chunksize=1000, callback=None):
        self.fields = set()
        super().__init__(table, chunksize, callback)

    def insert(self, item):
        self.fields.update(item.keys())
        super()._queue_add(item)

    def flush(self):
        for item in self.queue:
            for field in self.fields:
                item[field] = item.get(field)
        if self.callback is not None:
            self.callback(self.queue)
        self.table.insert_many(self.queue)
        super().flush()


class ChunkedUpdate(_Chunker):
    """Batch up update operations
    with ChunkedUpdate(my_table) as updater:
        updater(row)

    Rows will be updated in groups of `chunksize` (defaulting to 1000). An
    optional callback can be provided that will be called before the update.
    This callback takes one parameter which is the queue which is about to be
    updated into the database
    """

    def __init__(self, table, keys, chunksize=1000, callback=None):
        self.keys = None
        super().__init__(keys, table, callback)

    def update(self, item):
        super()._queue_add(item)

    def flush(self):
        if self.queue:
            if self.callback is not None:
                self.callback(self.queue)
        
            for item in self.queue:
                # Extract the key values to identify the record to update
                key_values = {k: item[k] for k in self.keys if k in item}
                # Extract the values to update (excluding key fields)
                update_values = {k: v for k, v in item.items() if k not in self.keys}
            
                # Update the record in the table
                self.table.update(key_values, update_values)
        
            super().flush()