from typing import TypeVar, Generic, Callable

from wpilib import RobotController, RobotBase

T = TypeVar("T")


class Cache(Generic[T]):
    """
    Cache for frequently requested data.
    """

    """
    Cached Value
    """
    _value: T

    """
    Supplier for cached value
    """
    _supplier: Callable[[], T]

    """
    Timestamp in microseconds
    """
    timestamp: int

    """
    Validity period in microseconds
    """
    validitiyPeriod: int

    def __init__(self, val: Callable[[], T], validityPeriod: int) -> None:
        self._value = val()
        self._supplier = val
        self.validitiyPeriod = validityPeriod * 1000
        self.timestamp = RobotController.getFPGATime()

    def isStale(self) -> bool:
        """
        Check if the cache is stale.
        :return: True if the cache is stale, False otherwise.
        """
        return RobotController.getFPGATime() - self.timestamp > self.validitiyPeriod

    def update(self) -> "Cache[T]":
        """
        Update the cahce value and timestamp

        @return Cache used
        """

        self._value = self._supplier()
        self.timestamp = RobotController.getFPGATime()
        return self

    def updateSupplier(self, supplier: Callable[[], T]) -> "Cache[T]":
        """
        Update the supplier to a new source. Updates the values and timestamp

        @param val New supplier source
        @return Cache used for chaining
        """

        self._supplier = supplier
        self.update()
        return self

    def updateValidityPeriod(self, validityPeriod: int) -> "Cache[T]":
        """
        Update the validity period of the cache, also updates the value and timestamp

        @param validityPeriod New validity period in milliseconds
        @return Cache used for chaining
        """

        self.validitiyPeriod = validityPeriod * 1000
        self.update()
        return self

    def getValue(self) -> T:
        """
        Get the cached value. If the cache is stale, update it first.

        :return: Cached value
        """

        if self.isStale() or RobotBase.isSimulation():
            self.update()
        return self._value

    @property
    def value(self) -> T:
        """
        Get the cached value. If the cache is stale, update it first.

        :return: Cached value
        """

        if self.isStale() or RobotBase.isSimulation():
            self.update()
        return self._value
