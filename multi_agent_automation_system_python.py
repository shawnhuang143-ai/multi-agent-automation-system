# Multi-Agent Collaborative Automation System
# Simple but complete example using asyncio

import asyncio
import random

class Message:
    def __init__(self, sender, receiver, content):
        self.sender = sender
        self.receiver = receiver
        self.content = content

class Agent:
    def __init__(self, name, system):
        self.name = name
        self.system = system
        self.inbox = asyncio.Queue()

    async def send(self, receiver, content):
        msg = Message(self.name, receiver, content)
        await self.system.route(msg)

    async def receive(self):
        return await self.inbox.get()

    async def run(self):
        raise NotImplementedError

class ManagerAgent(Agent):
    async def run(self):
        tasks = ["task1", "task2", "task3"]
        for task in tasks:
            worker = random.choice(self.system.workers)
            print(f"[Manager] Assigning {task} to {worker.name}")
            await self.send(worker.name, task)

class WorkerAgent(Agent):
    async def run(self):
        while True:
            msg = await self.receive()
            print(f"[{self.name}] Received: {msg.content}")
            await asyncio.sleep(random.uniform(0.5, 2))
            result = f"{msg.content} done by {self.name}"
            await self.send("Coordinator", result)

class CoordinatorAgent(Agent):
    async def run(self):
        completed = []
        while True:
            msg = await self.receive()
            print(f"[Coordinator] Got result: {msg.content}")
            completed.append(msg.content)
            if len(completed) >= 3:
                print("[Coordinator] All tasks completed:")
                for c in completed:
                    print(" -", c)
                break

class MultiAgentSystem:
    def __init__(self):
        self.agents = {}
        self.workers = []

    def register(self, agent):
        self.agents[agent.name] = agent
        if isinstance(agent, WorkerAgent):
            self.workers.append(agent)

    async def route(self, message):
        receiver = self.agents.get(message.receiver)
        if receiver:
            await receiver.inbox.put(message)

    async def run(self):
        tasks = []
        for agent in self.agents.values():
            tasks.append(asyncio.create_task(agent.run()))
        await asyncio.gather(*tasks)

# ---- Main ----

async def main():
    system = MultiAgentSystem()

    manager = ManagerAgent("Manager", system)
    coordinator = CoordinatorAgent("Coordinator", system)

    workers = [WorkerAgent(f"Worker{i}", system) for i in range(3)]

    system.register(manager)
    system.register(coordinator)
    for w in workers:
        system.register(w)

    # Start manager separately so it assigns tasks first
    await manager.run()

    await asyncio.gather(
        coordinator.run(),
        *(w.run() for w in workers)
    )

if __name__ == "__main__":
    asyncio.run(main())
