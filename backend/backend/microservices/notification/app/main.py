
"""Notification microservice - FastAPI + Eureka Discovery."""

import os
import json
import asyncio
from contextlib import asynccontextmanager
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from fastapi import FastAPI
from app.routers import notification


PORT = int(os.getenv("PORT", "8084"))

EUREKA_URL = os.getenv(
    "EUREKA_URL",
    "http://localhost:8761/eureka"
)

APP_NAME = "NOTIFICATION"
INSTANCE_ID = f"localhost:notification:{PORT}"


# Informations de l'instance pour Eureka
INSTANCE = {
    "instance": {
        "instanceId": INSTANCE_ID,
        "hostName": "localhost",
        "app": APP_NAME,
        "ipAddr": "127.0.0.1",
        "status": "UP",
        "port": {
            "$": PORT,
            "@enabled": True
        },
        "securePort": {
            "$": 443,
            "@enabled": False
        },
        "vipAddress": "notification",
        "dataCenterInfo": {
            "@class": "com.netflix.appinfo.InstanceInfo$DefaultDataCenterInfo",
            "name": "MyOwn"
        },
        "leaseInfo": {
            "renewalIntervalInSecs": 30,
            "durationInSecs": 90
        },
        "homePageUrl": f"http://localhost:{PORT}/",
        "statusPageUrl": f"http://localhost:{PORT}/swagger-ui",
        "healthCheckUrl": f"http://localhost:{PORT}/v3/api-docs"
    }
}


# Envoyer une requete HTTP a Eureka
def eureka_request(method, url, payload=None):
    data = None

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    elif method in ("PUT", "POST"):
        data = b""

    request = Request(
        url,
        data=data,
        method=method,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    )

    try:
        with urlopen(request, timeout=3) as response:
            return response.status

    except HTTPError as error:
        return error.code


# Enregistrement et heartbeat automatique
async def eureka_registration_loop():
    registered = False

    while True:
        try:
            if not registered:
                status = await asyncio.to_thread(
                    eureka_request,
                    "POST",
                    f"{EUREKA_URL}/apps/{APP_NAME}",
                    INSTANCE
                )

                if status in (200, 204):
                    registered = True
                    print("NOTIFICATION registered with Eureka")

                else:
                    print(
                        f"Eureka registration failed: HTTP {status}"
                    )

            else:
                status = await asyncio.to_thread(
                    eureka_request,
                    "PUT",
                    f"{EUREKA_URL}/apps/{APP_NAME}/{INSTANCE_ID}"
                )

                if status == 404:
                    registered = False

                elif status not in (200, 204):
                    registered = False
                    print(
                        f"Eureka heartbeat failed: HTTP {status}"
                    )

        except Exception as error:
            registered = False
            print(f"Eureka connection error: {error}")

        await asyncio.sleep(30 if registered else 10)


# Demarrage et arret de FastAPI
@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(
        eureka_registration_loop()
    )

    yield

    task.cancel()

    try:
        await task
    except asyncio.CancelledError:
        pass

    try:
        await asyncio.to_thread(
            eureka_request,
            "DELETE",
            f"{EUREKA_URL}/apps/{APP_NAME}/{INSTANCE_ID}"
        )
        print("NOTIFICATION unregistered from Eureka")

    except Exception as error:
        print(f"Eureka deregistration error: {error}")


# Application FastAPI
app = FastAPI(
    title="Notification Microservice API",
    version="1.0.0",
    description=(
        "Notification microservice (Python / FastAPI, no database). "
        "Only the hello endpoint is implemented; "
        "the notification logic is to be developed by students."
    ),
    contact={"name": "Badia Abouhdid"},
    servers=[
        {
            "url": f"http://localhost:{PORT}",
            "description": "Local"
        }
    ],
    docs_url="/swagger-ui",
    openapi_url="/v3/api-docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Routes existantes du professeur
app.include_router(notification.router)

# TODO (students): if you add other routers, include them here.


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=PORT,
        reload=True
    )
