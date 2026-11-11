
from intelligence.brain import talk_to_aura

print("================================")
print("       AURA MEMORY TEST")
print("================================")

first = talk_to_aura(
    "Remember this: my favourite project is AURA."
)

print("\nAURA:", first)

second = talk_to_aura(
    "What is my favourite project?"
)

print("\nAURA:", second)
