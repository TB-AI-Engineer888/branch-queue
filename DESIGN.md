# Design notes

## Separate queue per service type

Each service type has its own deque. `call_next` removes the front of that service's deque with `popleft`. It does not look at tickets waiting for any other service, so the removal stays constant time no matter how many people are waiting for the other services.

A single shared list would hold every client in one sequence. `call_next` for one service would walk that list until it found the first ticket of that service. The walk gets longer as more people wait for other services.

## Two agents calling call_next at the same moment

The first change to that service queue must be the removal of the client at the front. The removal has to finish before the ticket is given to the agent.

`call_next` does this with `popleft` and returns the ticket that `popleft` removed. That ticket is already out of the queue when it is returned.

If both agents first read who is at the front and only afterwards removed that client, both could be given the same ticket. Reading first and removing later is the order that allows the same client to be called twice. Removing the front client first, and finishing that removal before the ticket is returned, is the order that prevents it.

A second `call_next` on the same service then takes whoever is now at the front, or finds that queue empty.
