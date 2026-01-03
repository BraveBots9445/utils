class LoggableMotor:
    """
    An interface for motors that support logging.
    """

    def logData(self) -> None:
        """
        Log motor data to the appropriate logging system.
        This should be over networktables.
        """
        raise NotImplementedError("logData method must be implemented by subclasses")
