# Chapter 10: two test clients. Neither may see the other's memory.
from memory import memory, recall_memory, save_to_memory

QUESTION = "What is the budget?"

save_to_memory("Budget", "Our budget is $4,100.", client_id="test_a")
save_to_memory("Budget", "Our budget is $9,900.", client_id="test_b")

a = recall_memory(QUESTION, client_id="test_a") or ""
b = recall_memory(QUESTION, client_id="test_b") or ""

# take the two test clients out of the real memory again
memory.delete(where={"client_id": {"$in": ["test_a", "test_b"]}})

print("Client A sees:", a)
print("Client B sees:", b)

if "4,100" in a and "9,900" in b and "9,900" not in a and "4,100" not in b:
    print("\nPASS: each client sees only their own memory.")
else:
    print("\nFAIL: a client saw the wrong memory. Do not launch.")
