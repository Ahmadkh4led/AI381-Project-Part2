import pytest

from agent.tools import StudentPredictionTool


VALID_DATA = {
    "studytime": 3,
    "failures": 0,
    "absences": 2,
    "Medu": 3,
    "Fedu": 2,
    "traveltime": 1,
    "goout": 3,
    "health": 4,
    "freetime": 2,
}


class FakePart1Client:
    def __init__(self):
        self.called = False
        self.received_data = None

    async def predict(self, student_data):
        self.called = True
        self.received_data = student_data
        return {"predicted_grade": 13.24}


@pytest.mark.asyncio
async def test_valid_data_reaches_part1():
    client = FakePart1Client()
    tool = StudentPredictionTool(client=client)

    result = await tool.execute(VALID_DATA)

    assert client.called is True
    assert client.received_data == VALID_DATA
    assert result["predicted_grade"] == 13.24


@pytest.mark.asyncio
async def test_invalid_studytime_is_rejected():
    client = FakePart1Client()
    tool = StudentPredictionTool(client=client)

    invalid_data = {**VALID_DATA, "studytime": 5}

    with pytest.raises(ValueError, match="Invalid student data"):
        await tool.execute(invalid_data)

    assert client.called is False


@pytest.mark.asyncio
async def test_missing_field_is_rejected():
    client = FakePart1Client()
    tool = StudentPredictionTool(client=client)

    invalid_data = VALID_DATA.copy()
    del invalid_data["Medu"]

    with pytest.raises(ValueError, match="Invalid student data"):
        await tool.execute(invalid_data)

    assert client.called is False


@pytest.mark.asyncio
async def test_extra_field_is_rejected():
    client = FakePart1Client()
    tool = StudentPredictionTool(client=client)

    invalid_data = {**VALID_DATA, "unknown_field": 10}

    with pytest.raises(ValueError, match="Invalid student data"):
        await tool.execute(invalid_data)

    assert client.called is False
