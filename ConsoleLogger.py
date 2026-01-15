from enum import Enum

from wpilib import (
    RobotBase,
    reportWarning,
    reportError,
    Timer,
    Notifier,
    DriverStation,
    RobotController,
)

from utils.Cache import Cache
from utils.LoggableMotor import LoggableMotor


class SeverityLevel(Enum):
    """
    A class to define severity levels for logging messages.
    """

    """
    Informational messages that highlight the progress of the application at coarse-grained level.
    """
    INFO = 0

    """
    Potentially harmful situations which still allow the application to continue running.
    """
    WARNING = 1

    """
    Error events that might still allow the application to continue running.
    """
    ERROR = 2


class ConsoleLogger:
    """
    A logger to print messages to the console periodically instead of all over the place
    This optimizes CPU usage by buffering the output and sending it all at once.
    It also makes formatting nicer.

    This should be used as a static class and will never be constructed.

    It also includes some useful utilities to get information about how the robot is running
    """

    _isReal: bool = RobotBase.isReal()

    _infoBuf: list[str] = []
    _warningBuf: list[str] = []
    _errorBuf: list[str] = []

    _motors: list[LoggableMotor] = []

    _runningOnField: Cache[bool] = Cache(DriverStation.isFMSAttached, 20_000)

    _periodicNotifier: Notifier | None = None
    _motorNotifier: Notifier | None = None

    @staticmethod
    def log(message: str, severity: SeverityLevel = SeverityLevel.INFO) -> None:
        """
        Log a message to the console with the given severity level.
        This should not be used for periodic message sending. For that, use subsystem networktables.
        This should only be for status messages, warnings, and errors and should mostly be strings being output instead of numeric values
        """
        if not message:
            return
        if severity == SeverityLevel.INFO:
            if message not in ConsoleLogger._infoBuf:
                ConsoleLogger._infoBuf.append(message)
        elif severity == SeverityLevel.WARNING:
            if message not in ConsoleLogger._warningBuf:
                ConsoleLogger._warningBuf.append(message)
        elif severity == SeverityLevel.ERROR:
            if message not in ConsoleLogger._errorBuf:
                ConsoleLogger._errorBuf.append(message)

    @staticmethod
    def info(message: str) -> None:
        """
        Log an informational message to the console.
        Wrapper for ConsoleLogger.log(message, SeverityLevel.INFO)
        Avoid using this periodically
        """
        ConsoleLogger.log(message, SeverityLevel.INFO)

    @staticmethod
    def warn(message: str) -> None:
        """
        Log a warning message to the console.
        Wrapper for ConsoleLogger.log(message, SeverityLevel.WARNING)
        Avoid using this periodically
        """

        ConsoleLogger.log(message, SeverityLevel.WARNING)

    @staticmethod
    def error(message: str) -> None:
        """
        Log an error message to the console.
        Wrapper for ConsoleLogger.log(message, SeverityLevel.ERROR)
        Avoid using this periodically
        """
        ConsoleLogger.log(message, SeverityLevel.ERROR)

    @staticmethod
    def flush() -> None:
        """
        Print all buffered log messages to the console and clear the buffers.
        """
        if ConsoleLogger._motorNotifier is None:
            for motor in ConsoleLogger._motors:
                motor.logData()
        if (
            len(ConsoleLogger._infoBuf) == 0
            and len(ConsoleLogger._warningBuf) == 0
            and len(ConsoleLogger._errorBuf) == 0
        ):
            return
        print(f"---- Console Logger Out Start {Timer.getFPGATimestamp()}----")
        print("[INFO]" + "[INFO]\n".join(ConsoleLogger._infoBuf))
        for msg in ConsoleLogger._warningBuf:
            reportWarning(msg)
        for msg in ConsoleLogger._errorBuf:
            reportError(msg)
        print("---- Console Logger Out End ----")

        ConsoleLogger._infoBuf.clear()
        ConsoleLogger._warningBuf.clear()
        ConsoleLogger._errorBuf.clear()

    @staticmethod
    def flushMotors() -> None:
        """
        Flush the motors' log data to the console.
        This is useful if a separate notifier is being used for motor logging.
        It should be run more frequently than the main flush to ensure motor data is up to date.
        """
        for motor in ConsoleLogger._motors:
            motor.logData()

    @staticmethod
    def setRunningOnField(runningOnField: bool) -> None:
        """
        Set whether the robot is running on the field or not.
        This can be used to adjust logging behavior if needed.
        If runningOnField is True, logging will be reduced to minimize console output.
        """
        ConsoleLogger._runningOnField.updateSupplier(lambda: runningOnField)

    @staticmethod
    def setPeriodic(period: float) -> None:
        """
        Set up a periodic flush of the console logger at the given period in seconds
        If using this, do not call flush() manually.
        This uses wpilib's Notifier class to schedule the flush.
        This will apply to motors registered with registerMotor if no other notifier is set for them.
        """
        ConsoleLogger.stopPeriodic()
        ConsoleLogger._periodicNotifier = Notifier(ConsoleLogger.flush)
        ConsoleLogger._periodicNotifier.startPeriodic(period)

        if ConsoleLogger._motorNotifier is None:
            ConsoleLogger._motorNotifier = Notifier(ConsoleLogger.flushMotors)
            ConsoleLogger._motorNotifier.startPeriodic(period)

    @staticmethod
    def stopPeriodic() -> None:
        """
        Stop the periodic flush of the console logger.
        This will not stop motor logging if a separate notifier was set for them. See ConsoleLogger.stopMotorPeriodic().
        """
        if ConsoleLogger._periodicNotifier is not None:
            ConsoleLogger._periodicNotifier.stop()

    @staticmethod
    def registerMotor(motor: LoggableMotor) -> None:
        """
        Register a LoggableMotor to be logged  whenever this ConsoleLogger flushes.
        """
        ConsoleLogger._motors.append(motor)

    @staticmethod
    def unregisterMotor(motor: LoggableMotor) -> None:
        """
        Unregister a LoggableMotor from being logged whenever this ConsoleLogger flushes.
        """
        if motor in ConsoleLogger._motors:
            ConsoleLogger._motors.remove(motor)

    @staticmethod
    def setMotorPeriodic(period: float) -> None:
        """
        Set up a periodic flush of the motors' log data at the given period in seconds.
        This uses wpilib's Notifier class to schedule logging
        This can be set to be much more frequent than the main flush to ensure motor data is up to date.
        """
        ConsoleLogger.stopMotorPeriodic()
        ConsoleLogger._motorNotifier = Notifier(ConsoleLogger.flushMotors)
        ConsoleLogger._motorNotifier.startPeriodic(period)

    @staticmethod
    def stopMotorPeriodic() -> None:
        """
        Stop the periodic flush of the motors' log data.
        """
        if ConsoleLogger._motorNotifier is not None:
            ConsoleLogger._motorNotifier.stop()

    @staticmethod
    def isSimulation() -> bool:
        """
        Check if the code is running in simulation.
        :return: True if running in simulation, False otherwise.
        """
        return not ConsoleLogger._isReal

    @staticmethod
    def isReal() -> bool:
        """
        Check if the code is running on real hardware.
        :return: True if running on real hardware, False otherwise.
        """
        return ConsoleLogger._isReal

    @staticmethod
    def isRunningOnField() -> bool:
        """
        Check if the robot is running on the field.
        :return: True if running on the field, False otherwise.
        """
        return ConsoleLogger._runningOnField.value

    @staticmethod
    def isRunningOnProdBot() -> bool:
        """
        Check if the robot is running on the production robot.
        This is checked through the roborio comment string. If it is not "DEV", we default to True (production bot).
        :return: True if running on the production robot, False otherwise.
        """
        return RobotController.getComments() != "DEV"
