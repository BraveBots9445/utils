from typing import Any, Callable

from ntcore.util import ntproperty
from ntcore import NetworkTableInstance, NetworkTableType

from utils.ConsoleLogger import ConsoleLogger


def nttunable(
    key: str,
    defaultValue: Any,
    *,
    tunable: Callable[[], bool] = ConsoleLogger._runningOnField.getValue,
    writeDefault: bool = True,
    doc: str = None,
    persistent: bool = False,
    type: NetworkTableType | None = None,
    inst: NetworkTableInstance | None = None,
):
    """
    This is an addition to the ntproperty function from ntcore that creates an ntproperty which will sometimes just act as an Any which is not tunable and it written to the dashboard on creation
    The only difference is that this has an additional parameter "tunable" which if returns a False will make this property not tunable from the dashboard
    By default, tunable is set to ConsoleLogger._runningOnField.getValue which makes it untunable when running on the field
    Below is the original docstring from ntproperty:

    A property that you can add to your classes to access NetworkTables variables like a normal variable.

    Parameters
    key
    A full NetworkTables key (eg /SmartDashboard/foo)

    defaultValue : any
    Default value to use if not in the table

    writeDefault
    If True, put the default value to the table, overwriting existing values

    doc
    If given, will be the docstring of the property.

    persistent
    If True, persist set values across restarts. writeDefault is ignored if this is True.

    type
    Specify the type of this entry. If not specified, will autodetect the type from the default value

    inst
    The NetworkTables instance to use.

    Example usage:

        class Foo(object):

            something = ntproperty('/SmartDashboard/something', True)

            ...

            def do_thing(self):
                if self.something:    # reads from value
                    ...

                    self.something = False # writes value
    note

    When using empty lists/tuples, you must explicitly specify the type.

    warning

    This function assumes that the value's type never changes. If it does, you'll get really strange errors... so don't do that.
    """

    if tunable():
        return ntproperty(
            key,
            defaultValue,
            writeDefault=writeDefault,
            doc=doc,
            persistent=persistent,
            type=type,
            inst=inst,
        )
    else:
        (inst or NetworkTableInstance.getDefault()).getEntry(f"{key}_NonTune").setValue(
            defaultValue
        )
        return defaultValue
