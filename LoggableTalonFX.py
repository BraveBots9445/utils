from enum import Enum

from phoenix6 import CANBus
from phoenix6.hardware import TalonFX
from phoenix6.status_signal import StatusSignal

from ntcore import NetworkTableInstance

from utils.ConsoleLogger import ConsoleLogger
from utils.LoggableMotor import LoggableMotor


class LoggingVerbosity(Enum):
    """
    A class to define logging verbosity levels for the LoggableTalonFX.
    """

    """
    Do no logging. The TalonFX will operate normally.
    """
    NONE = 0

    """
    Log only basic information. 
    Current
    Position
    Velocity
    """
    BASIC = 1

    """
    Log all fields
    """
    ALL = 2


class LoggableTalonFX(TalonFX, LoggableMotor):
    def __init__(
        self,
        device_id: int,
        canbus: str | CANBus = "",
        logPath: str = "",
        logVerbosity: LoggingVerbosity = LoggingVerbosity.BASIC,
    ):
        """
        Create a Loggable TalonFX instance.

        @param device_id The CAN ID of the TalonFX
        @param canbus The CAN bus the TalonFX is on ("" or "rio" for roborio canbus, otherwise, the name of the canivore)
        @param logPath The NetworkTables path to log to. If empty, defaults to "TalonFX_<device_id>"
        @param logVerbosity The LoggingVerbosity level of logging to use
        """
        super().__init__(device_id, canbus)

        self.logVerbosity = logVerbosity

        if logPath != "":
            self.table = NetworkTableInstance.getDefault().getTable(logPath)
        else:
            self.table = NetworkTableInstance.getDefault().getTable(
                f"TalonFX_{device_id}"
            )

        if self.logVerbosity == LoggingVerbosity.NONE:
            self.methods = []
        elif self.logVerbosity == LoggingVerbosity.BASIC:
            self.methods = [
                "get",
                "get_duty_cycle",
                "get_velocity",
                "get_position",
                "get_torque_current",
                "get_closed_loop_reference",
                "get_rotor_position",
                "get_rotor_velocity",
            ]

        else:
            self.methods = [
                func
                for func in dir(self)
                if callable(getattr(self, func)) and func.startswith("get_")
            ] + ["has_reset_occurred"]

    def logData(self) -> None:
        """
        Log the data to NetworkTables
        """
        for methodName in self.methods:
            try:
                method = getattr(self, methodName)
                value = method()
                if isinstance(value, StatusSignal):
                    value = value.value
                if methodName.startswith("get_"):
                    methodName = methodName[4:]
                self.table.putValue(methodName, value)
            except Exception as e:
                ConsoleLogger.warn(
                    f"LoggableTalonFX: Failed to log {methodName} - {e}",
                )
