import unittest
import textwrap
import httpretty
import json
import pytest
from sure import expect

from six import u, PY2, PY3
from expects import *
from opentok import Client, WebSocketAudioConnection, __version__
from opentok.exceptions import InvalidWebSocketOptionsError, InvalidMediaModeError
from .validate_jwt import validate_jwt_header


class OpenTokAudioConnectorLiteTest(unittest.TestCase):
    @httpretty.activate
    def test_connect_audio_to_websocket_with_bidirectional(self):
        httpretty.register_uri(
            httpretty.POST,
            u(f"https://api.opentok.com/v2/project/{self.api_key}/connect"),
            body=self.response_body,
            status=200,
            content_type=u("application/json"),
        )

        websocket_options = {"uri": "wss://service.com/ws-endpoint", "bidirectional": True}

        websocket_audio_connection = self.opentok.connect_audio_to_websocket(
            self.session_id, self.token, websocket_options
        )

        validate_jwt_header(self, httpretty.last_request().headers[u("x-opentok-auth")])
        expect(httpretty.last_request().headers[u("user-agent")]).to(contain(u("OpenTok-Python-SDK/") + __version__))
        expect(httpretty.last_request().headers[u("content-type")]).to(equal(u("application/json")))
        if PY2:
            body = json.loads(httpretty.last_request().body)
        if PY3:
            body = json.loads(httpretty.last_request().body.decode("utf-8"))

        expect(body).to(have_key(u("token")))
        expect(body["websocket"]).to(have_key("bidirectional"))
        expect(body["websocket"]["bidirectional"]).to(be_true)
        expect(websocket_audio_connection).to(be_a(WebSocketAudioConnection))
        expect(websocket_audio_connection).to(have_property(u("id"), u("b0a5a8c7-dc38-459f-a48d-a7f2008da853")))
        expect(websocket_audio_connection).to(have_property(u("connectionId"), u("e9f8c166-6c67-440d-994a-04fb6dfed007")))
        # The bidirectional property should be present (None if not in response, True if in response)
        expect(hasattr(websocket_audio_connection, "bidirectional")).to(be_true)
    def setUp(self):
        self.api_key = u("123456")
        self.api_secret = u("1234567890abcdef1234567890abcdef1234567890")
        self.opentok = Client(self.api_key, self.api_secret)
        self.session_id = u("2_MX4xMDBfjE0Mzc2NzY1NDgwMTJ-TjMzfn4")
        self.token = u("1234-5678-9012")
        self.response_body = textwrap.dedent(
            u(
                """ \
                    {
                        "id": "b0a5a8c7-dc38-459f-a48d-a7f2008da853",
                        "connectionId": "e9f8c166-6c67-440d-994a-04fb6dfed007"
                    }
                """
            )
        )

    @httpretty.activate
    def test_connect_audio_to_websocket(self):
        httpretty.register_uri(
            httpretty.POST,
            u(f"https://api.opentok.com/v2/project/{self.api_key}/connect"),
            body=self.response_body,
            status=200,
            content_type=u("application/json"),
        )

        websocket_options = {"uri": "wss://service.com/ws-endpoint"}

        websocket_audio_connection = self.opentok.connect_audio_to_websocket(
            self.session_id, self.token, websocket_options
        )

        validate_jwt_header(self, httpretty.last_request().headers[u("x-opentok-auth")])
        expect(httpretty.last_request().headers[u("user-agent")]).to(contain(u("OpenTok-Python-SDK/") + __version__))
        expect(httpretty.last_request().headers[u("content-type")]).to(equal(u("application/json")))
        # non-deterministic json encoding. have to decode to test it properly
        if PY2:
            body = json.loads(httpretty.last_request().body)
        if PY3:
            body = json.loads(httpretty.last_request().body.decode("utf-8"))

        expect(body).to(have_key(u("token")))
        expect(websocket_audio_connection).to(be_a(WebSocketAudioConnection))
        expect(websocket_audio_connection).to(have_property(u("id"), u("b0a5a8c7-dc38-459f-a48d-a7f2008da853")))
        expect(websocket_audio_connection).to(
            have_property(u("connectionId"), u("e9f8c166-6c67-440d-994a-04fb6dfed007"))
        )

    @httpretty.activate
    def test_connect_audio_to_websocket_custom_options(self):
        httpretty.register_uri(
            httpretty.POST,
            u(f"https://api.opentok.com/v2/project/{self.api_key}/connect"),
            body=self.response_body,
            status=200,
            content_type=u("application/json"),
        )

        websocket_options = {
            "uri": "wss://service.com/ws-endpoint",
            "streams": ["stream-id-1", "stream-id-2"],
            "headers": {"WebSocketHeader": "Sent via Audio Connector API"},
        }

        websocket_audio_connection = self.opentok.connect_audio_to_websocket(
            self.session_id, self.token, websocket_options
        )

        validate_jwt_header(self, httpretty.last_request().headers[u("x-opentok-auth")])
        expect(httpretty.last_request().headers[u("user-agent")]).to(contain(u("OpenTok-Python-SDK/") + __version__))
        expect(httpretty.last_request().headers[u("content-type")]).to(equal(u("application/json")))
        # non-deterministic json encoding. have to decode to test it properly
        if PY2:
            body = json.loads(httpretty.last_request().body)
        if PY3:
            body = json.loads(httpretty.last_request().body.decode("utf-8"))

        expect(body).to(have_key(u("token")))
        expect(websocket_audio_connection).to(be_a(WebSocketAudioConnection))
        expect(websocket_audio_connection).to(have_property(u("id"), u("b0a5a8c7-dc38-459f-a48d-a7f2008da853")))
        expect(websocket_audio_connection).to(
            have_property(u("connectionId"), u("e9f8c166-6c67-440d-994a-04fb6dfed007"))
        )

    @httpretty.activate
    def test_connect_audio_to_websocket_media_mode_error(self):
        httpretty.register_uri(
            httpretty.POST,
            u(f"https://api.opentok.com/v2/project/{self.api_key}/connect"),
            body={},
            status=409,
            content_type=u("application/json"),
        )

        websocket_options = {"uri": "wss://service.com/ws-endpoint"}

        session_id = "session-where-mediaMode=relayed-was-selected"

        with self.assertRaises(InvalidMediaModeError) as context:
            self.opentok.connect_audio_to_websocket(session_id, self.token, websocket_options)
        self.assertTrue(
            "Only routed sessions are allowed to initiate Audio Connector WebSocket connections."
            in str(context.exception)
        )

        validate_jwt_header(self, httpretty.last_request().headers[u("x-opentok-auth")])
        expect(httpretty.last_request().headers[u("user-agent")]).to(contain(u("OpenTok-Python-SDK/") + __version__))
        expect(httpretty.last_request().headers[u("content-type")]).to(equal(u("application/json")))

    def test_connect_audio_to_websocket_invalid_options_type_error(self):
        websocket_options = "wss://service.com/ws-endpoint"
        with self.assertRaises(InvalidWebSocketOptionsError) as context:
            self.opentok.connect_audio_to_websocket(self.session_id, self.token, websocket_options)
        self.assertTrue("Must pass WebSocket options as a dictionary." in str(context.exception))

    def test_connect_audio_to_websocket_missing_uri_error(self):
        websocket_options = {}
        with self.assertRaises(InvalidWebSocketOptionsError) as context:
            self.opentok.connect_audio_to_websocket(self.session_id, self.token, websocket_options)
        self.assertTrue("Provide a WebSocket URI." in str(context.exception))

    @httpretty.activate
    def test_connect_audio_to_websocket_with_audio_transport_json(self):
        httpretty.register_uri(
            httpretty.POST,
            u(f"https://api.opentok.com/v2/project/{self.api_key}/connect"),
            body=self.response_body,
            status=200,
            content_type=u("application/json"),
        )

        websocket_options = {
            "uri": "wss://service.com/ws-endpoint",
            "audio_transport": {
                "transport": "json",
                "encoding": "base64",
            },
        }

        websocket_audio_connection = self.opentok.connect_audio_to_websocket(
            self.session_id, self.token, websocket_options
        )

        if PY3:
            body = json.loads(httpretty.last_request().body.decode("utf-8"))

        expect(body["websocket"]).to(have_key("audioTransport"))
        expect(body["websocket"]).not_to(have_key("audio_transport"))
        parsed = json.loads(body["websocket"]["audioTransport"])
        expect(parsed["transport"]).to(equal("json"))
        expect(parsed["encoding"]).to(equal("base64"))
        expect(websocket_audio_connection).to(be_a(WebSocketAudioConnection))

    @httpretty.activate
    def test_connect_audio_to_websocket_with_audio_transport_full(self):
        httpretty.register_uri(
            httpretty.POST,
            u(f"https://api.opentok.com/v2/project/{self.api_key}/connect"),
            body=self.response_body,
            status=200,
            content_type=u("application/json"),
        )

        websocket_options = {
            "uri": "wss://service.com/ws-endpoint",
            "audio_transport": {
                "transport": "json",
                "encoding": "base64",
                "audio_field": "data",
                "static_fields": {"event": "media"},
            },
        }

        websocket_audio_connection = self.opentok.connect_audio_to_websocket(
            self.session_id, self.token, websocket_options
        )

        if PY3:
            body = json.loads(httpretty.last_request().body.decode("utf-8"))

        parsed = json.loads(body["websocket"]["audioTransport"])
        expect(parsed["transport"]).to(equal("json"))
        expect(parsed["encoding"]).to(equal("base64"))
        expect(parsed["audio_field"]).to(equal("data"))
        expect(parsed["static_fields"]).to(equal({"event": "media"}))
        expect(websocket_audio_connection).to(be_a(WebSocketAudioConnection))

    @httpretty.activate
    def test_connect_audio_to_websocket_with_binary_transport(self):
        httpretty.register_uri(
            httpretty.POST,
            u(f"https://api.opentok.com/v2/project/{self.api_key}/connect"),
            body=self.response_body,
            status=200,
            content_type=u("application/json"),
        )

        websocket_options = {
            "uri": "wss://service.com/ws-endpoint",
            "audio_transport": {
                "transport": "binary",
            },
        }

        websocket_audio_connection = self.opentok.connect_audio_to_websocket(
            self.session_id, self.token, websocket_options
        )

        if PY3:
            body = json.loads(httpretty.last_request().body.decode("utf-8"))

        expect(body["websocket"]["audioTransport"]).to(equal('{"transport":"binary"}'))
        expect(websocket_audio_connection).to(be_a(WebSocketAudioConnection))

    @httpretty.activate
    def test_connect_audio_to_websocket_without_audio_transport(self):
        httpretty.register_uri(
            httpretty.POST,
            u(f"https://api.opentok.com/v2/project/{self.api_key}/connect"),
            body=self.response_body,
            status=200,
            content_type=u("application/json"),
        )

        websocket_options = {"uri": "wss://service.com/ws-endpoint"}

        self.opentok.connect_audio_to_websocket(
            self.session_id, self.token, websocket_options
        )

        if PY3:
            body = json.loads(httpretty.last_request().body.decode("utf-8"))

        expect(body["websocket"]).not_to(have_key("audioTransport"))
        expect(body["websocket"]).not_to(have_key("audio_transport"))

    def test_connect_audio_to_websocket_invalid_audio_transport_type(self):
        websocket_options = {
            "uri": "wss://service.com/ws-endpoint",
            "audio_transport": "invalid",
        }
        with self.assertRaises(InvalidWebSocketOptionsError) as context:
            self.opentok.connect_audio_to_websocket(self.session_id, self.token, websocket_options)
        self.assertTrue("'audio_transport' must be a dictionary if provided." in str(context.exception))

    def test_connect_audio_to_websocket_audio_transport_missing_transport(self):
        websocket_options = {
            "uri": "wss://service.com/ws-endpoint",
            "audio_transport": {"encoding": "base64"},
        }
        with self.assertRaises(InvalidWebSocketOptionsError) as context:
            self.opentok.connect_audio_to_websocket(self.session_id, self.token, websocket_options)
        self.assertTrue("'audio_transport' must include a 'transport' field." in str(context.exception))

    def test_connect_audio_to_websocket_audio_transport_invalid_transport(self):
        websocket_options = {
            "uri": "wss://service.com/ws-endpoint",
            "audio_transport": {"transport": "invalid"},
        }
        with self.assertRaises(InvalidWebSocketOptionsError) as context:
            self.opentok.connect_audio_to_websocket(self.session_id, self.token, websocket_options)
        self.assertTrue("'transport' must be one of" in str(context.exception))


@pytest.mark.parametrize("subscription_mode", ["selected", "all", "none"])
@httpretty.activate
def test_connect_audio_to_websocket_with_subscription_mode(subscription_mode):
    api_key = u("123456")
    opentok = Client(api_key, u("1234567890abcdef1234567890abcdef1234567890"))
    session_id = u("2_MX4xMDBfjE0Mzc2NzY1NDgwMTJ-TjMzfn4")
    token = u("1234-5678-9012")

    httpretty.register_uri(
        httpretty.POST,
        u(f"https://api.opentok.com/v2/project/{api_key}/connect"),
        body=u(
            "{\"id\": \"b0a5a8c7-dc38-459f-a48d-a7f2008da853\", "
            "\"connectionId\": \"e9f8c166-6c67-440d-994a-04fb6dfed007\"}"
        ),
        status=200,
        content_type=u("application/json"),
    )

    websocket_audio_connection = opentok.connect_audio_to_websocket(
        session_id,
        token,
        {
            "uri": "wss://service.com/ws-endpoint",
            "subscriptionMode": subscription_mode,
        },
    )

    if PY2:
        body = json.loads(httpretty.last_request().body)
    if PY3:
        body = json.loads(httpretty.last_request().body.decode("utf-8"))

    expect(body["websocket"]["subscriptionMode"]).to(equal(subscription_mode))
    expect(websocket_audio_connection).to(be_a(WebSocketAudioConnection))


@pytest.mark.parametrize("subscription_mode", ["invalid", "selecteds", None, 1])
def test_connect_audio_to_websocket_with_invalid_subscription_mode(subscription_mode):
    opentok = Client(u("123456"), u("1234567890abcdef1234567890abcdef1234567890"))
    websocket_options = {
        "uri": "wss://service.com/ws-endpoint",
        "subscriptionMode": subscription_mode,
    }

    with pytest.raises(InvalidWebSocketOptionsError, match="subscriptionMode"):
        opentok.connect_audio_to_websocket(
            u("2_MX4xMDBfjE0Mzc2NzY1NDgwMTJ-TjMzfn4"),
            u("1234-5678-9012"),
            websocket_options,
        )
