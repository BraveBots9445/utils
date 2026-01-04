from typing import TypeVar, Generic

from wpiutil import Sendable

from ntcore import NetworkTableInstance, Publisher

T = TypeVar("T")


class AutoLog(Generic[T]):
    """
    A class that automatically logs changes to a NetworkTableEntry.
    This is not tunable from the dashboard.
    Also note that this fails after internal mutation occurs on the value. For example, if T is a list, modifying elements of the list will not trigger an update, only reassiging the actual value will.
    """

    _pub: Publisher | None = None
    """
    The publisher for this AutoLog entry.
    """

    def __init__(
        self,
        key: str,
        initial_value: T,
        *,
        inst: NetworkTableInstance | None = None,
    ) -> None:
        """
        Constructs an object that will be automatically logged to NetworkTables under the given key.

        Note that this is not tunable from the dashboard.

        The type T (type of initial_value) must implement Sendable

        :param key: The NetworkTables key to log to.
        :param initial_value: The initial value to set.
        """
        self._key = key
        self._value = initial_value

        if inst is None:
            inst = NetworkTableInstance.getDefault()
        self._entry = inst.getEntry(key)

        if isinstance(initial_value, int):
            self._pub = inst.getIntegerTopic(key).publish()
        elif isinstance(initial_value, float):
            self._pub = inst.getDoubleTopic(key).publish()
        elif isinstance(initial_value, bool):
            self._pub = inst.getBooleanTopic(key).publish()
        elif isinstance(initial_value, str):
            self._pub = inst.getStringTopic(key).publish()
        elif isinstance(initial_value, list):
            if all(isinstance(i, int) for i in initial_value):
                self._pub = inst.getIntegerArrayTopic(key).publish()
            elif all(isinstance(i, float) for i in initial_value):
                self._pub = inst.getDoubleArrayTopic(key).publish()
            elif all(isinstance(i, bool) for i in initial_value):
                self._pub = inst.getBooleanArrayTopic(key).publish()
            elif len(initial_value) > 0 and all(
                isinstance(i, type(initial_value[0])) for i in initial_value
            ):
                self._pub = inst.getStructArrayTopic(
                    key, type(initial_value[0])
                ).publish()
            else:
                if not all(hasattr(i, "__str__") for i in initial_value):
                    raise TypeError(
                        "Autolog over iterables requires all elements to be of the same type or convertible to string"
                    )
                self._pub = inst.getStringArrayTopic(key).publish()
        else:
            self._pub = inst.getStructTopic(key, type(initial_value)).publish()

        # I am not sure why publisher itself does not enforce set, but this impl relies on it, so we just check the attr in init and trust that this method will work fine
        if not hasattr(self._pub, "set"):
            raise TypeError(
                "Selected publisher does not support set method, logging will fail"
            )
        self._pub.set(initial_value)

    def __get__(self, instance, owner) -> T:
        return self._value

    def __set__(self, instance, value: T) -> None:
        if value != self._value:
            self._value = value
            # I am not sure why publisher itself does not enforce set, but this impl relies on it, so we just check the attr in init and trust that this method will work fine
            self._pub.set(value)

    def __set_name__(self, owner, name) -> None:
        self._name = name
