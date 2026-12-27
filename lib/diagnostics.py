C_MODE_NORMAL = 0x1  # == b0001
C_MODE_DEGRADED = 0x3  # == b0011
C_MODE_FAILSAFE = 0x7  # == b0111

MODE_STR_DICT = {
    C_MODE_NORMAL: "NORMAL",
    C_MODE_DEGRADED: "DEGRADED",
    C_MODE_FAILSAFE: "FAILSAFE",
}


class SensorDiagnoser:

    VALID_MEASUREMENT_COUNT = 3
    MAX_READ_FAIL_COUNT = 3

    def __init__(self):
        self._read_fail_count = 0
        self._valid_value_count = 0
        self._error_flag = True
        self._is_last_value_valid = False
        pass

    def _is_valid(self, t, rh):
        """
        Checks validity of measurement values, temperature and realtive humidity.

        Args:
            t: Air temperature that just has been measured by sensor.
            rh: Relative humidity that just has been measured by sensor.

        Returns:
            True if valid, False on the other hand.
        """
        return (-40 <= t <= 80) and (0 <= rh <= 100)

    def _set_error_flag(self, flag: bool):
        """
        This method simply sets the error flag attribute.

        Args:
            flag: True or False boolean value.
        """
        self._error_flag = flag

    def _enter_normal_mode(self):
        """
        This metthod initializes attributes related to FAILSAFE to their initial values.
        """
        self._valid_value_count = 0
        self._read_fail_count = 0
        self._set_error_flag(False)
        self._is_last_value_valid = True

    def _attempt_recovery(self):
        """
        Attempts control mode state transition from FAILSAFE to NORMAL.
        The term 'recover(y)' means this state transition.

        The recovery will be successfully done if, and only if
        three consecutive measurements pass the test.

        If error flag is set to False then the attemption will be denied, ignored
        and RuntimeWarning will be raised.

        """
        if self._error_flag == False:
            return C_MODE_NORMAL

        self._valid_value_count += 1
        if self._valid_value_count == self.VALID_MEASUREMENT_COUNT:
            self._enter_normal_mode()
            return C_MODE_NORMAL
        else:
            return C_MODE_FAILSAFE

    def get_read_fail_count(self):
        return self._read_fail_count

    def diagnose_read_failure(self):
        """
        This method will diagnose the read failure by counting number of fails.

        If the count reaches 3, then C_MODE_FAILSAFE will be returned.
        Or, control mode that is passed as parameter will be returend.

        Args:
            ctx_control_mode: Control mode that is being managed by the context.

        Returns:
            C_MODE_FAILSAFE, if read fails consecutively 3 times.
            ctx_control_mode, if read does not fail 3 times consecutively.
        """
        self._read_fail_count += 1
        if self._read_fail_count >= self.MAX_READ_FAIL_COUNT:
            self._set_error_flag(True)
            # Init to 0 for the case when read fail occurs in the middle of recovery.
            self._valid_value_count = 0
            return C_MODE_FAILSAFE
        else:
            if self._error_flag:
                return C_MODE_FAILSAFE
            else:
                return C_MODE_NORMAL

    def diagnose_read(self, t, rh):
        """
        Check if both temperature and relative humidity that were just measured are having valid values.
        That is, this function checks whether both values are in the valid range.

        Note that, whenever this method is called, it means the sensor works without failure,
        regardless of the validation test result.

        Args:
            t: Air temperature that just has been measured by sensor.
            rh: Relative humidity that just has been measured by sensor.
        """
        if not self._is_valid(t, rh):
            # Init to 0 for the case where invalid value comes in the middle of recovery.
            self._valid_value_count = 0
            self._is_last_value_valid = False
            self._set_error_flag(True)
            return C_MODE_FAILSAFE

        self._is_last_value_valid = True

        # Init to 0 for the case when read fail occurs occasionally
        self._read_fail_count = 0
        return self._attempt_recovery()
