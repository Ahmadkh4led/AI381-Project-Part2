
import httpx
import pytest

from app.part1_client import Part1Client, Part1ClientError


@pytest.mark.asyncio
async def test_predict_success():
    def mock_handler(request):
        return httpx.Response(
            200,
            json={"predicted_grade": 13.5},
        )

    transport = httpx.MockTransport(mock_handler)
    client = Part1Client(
        "http://part1.test",
        transport=transport,
    )

    result = await client.predict({
        "studytime": 3,
        "failures": 0,
        "absences": 2,
        "Medu": 3,
        "Fedu": 2,
        "traveltime": 1,
        "goout": 3,
        "health": 4,
        "freetime": 2,
    })

    assert result["predicted_grade"] == 13.5


@pytest.mark.asyncio
async def test_predict_invalid_response():
    def mock_handler(request):
        return httpx.Response(
            200,
            json={"wrong_field": 10},
        )

    transport = httpx.MockTransport(mock_handler)
    client = Part1Client(
        "http://part1.test",
        transport=transport,
    )

    with pytest.raises(Part1ClientError):
        await client.predict({"studytime": 3})

@pytest.mark.asyncio
async def test_predict_connection_error():
    def mock_handler(request):
        raise httpx.ConnectError(
            "Connection refused",
            request=request,
        )

    transport = httpx.MockTransport(mock_handler)
    client = Part1Client(
        "http://part1.test",
        transport=transport,
    )

    with pytest.raises(Part1ClientError):
        await client.predict({"studytime": 3})
