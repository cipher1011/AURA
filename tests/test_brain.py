
from intelligence.brain import talk_to_aura

print("================================")
print("       AURA AI COMPANION")
print("================================")

print("\nConnecting to AURA...")

response = talk_to_aura(
    "Hello AURA. Introduce yourself and explain your purpose."
)

print("\nAURA:", response)
