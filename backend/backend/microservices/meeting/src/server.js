
const app = require('./app');

const PORT = Number(process.env.PORT || 8083);
const EUREKA_URL = 'http://localhost:8761/eureka';
const APP_NAME = 'MEETING';
const INSTANCE_ID = `localhost:meeting:${PORT}`;

let heartbeatTimer;

const instance = {
    instanceId: INSTANCE_ID,
    hostName: 'localhost',
    app: APP_NAME,
    ipAddr: '127.0.0.1',
    status: 'UP',
    port: {
        '$': PORT,
        '@enabled': true
    },
    securePort: {
        '$': 443,
        '@enabled': false
    },
    vipAddress: 'meeting',
    dataCenterInfo: {
        '@class': 'com.netflix.appinfo.InstanceInfo$DefaultDataCenterInfo',
        name: 'MyOwn'
    },
    leaseInfo: {
        renewalIntervalInSecs: 30,
        durationInSecs: 90
    },
    healthCheckUrl: `http://localhost:${PORT}/api/meetings/hello`,
    statusPageUrl: `http://localhost:${PORT}/swagger-ui`,
    homePageUrl: `http://localhost:${PORT}/`
};

async function registerWithEureka() {
    try {
        const response = await fetch(`${EUREKA_URL}/apps/${APP_NAME}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                Accept: 'application/json'
            },
            body: JSON.stringify({ instance })
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        console.log('MEETING registered with Eureka');
    } catch (error) {
        console.error('Eureka registration failed:', error.message);
    }
}

async function sendHeartbeat() {
    try {
        const response = await fetch(
            `${EUREKA_URL}/apps/${APP_NAME}/${INSTANCE_ID}`,
            { method: 'PUT' }
        );

        if (response.status === 404) {
            await registerWithEureka();
        } else if (!response.ok) {
            console.error(`Eureka heartbeat failed: ${response.status}`);
        }
    } catch (error) {
        console.error('Eureka unavailable:', error.message);
    }
}

const server = app.listen(PORT, async () => {
    console.log(`meeting microservice running on http://localhost:${PORT}`);
    console.log(`Swagger UI: http://localhost:${PORT}/swagger-ui`);

    await registerWithEureka();

    heartbeatTimer = setInterval(sendHeartbeat, 30000);
});

async function shutdown() {
    clearInterval(heartbeatTimer);

    try {
        await fetch(`${EUREKA_URL}/apps/${APP_NAME}/${INSTANCE_ID}`, {
            method: 'DELETE',
            signal: AbortSignal.timeout(3000)
        });
    } catch (error) {
        console.error('Eureka deregistration failed:', error.message);
    }

    server.close(() => process.exit(0));
    setTimeout(() => process.exit(1), 4000).unref();
}

process.on('SIGINT', shutdown);
process.on('SIGTERM', shutdown);
