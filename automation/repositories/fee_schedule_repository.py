from automation.repositories.base_repository import BaseRepository


class FeeScheduleRepository(BaseRepository):

    def __init__(self):

        super().__init__("fee_schedule.xlsx")