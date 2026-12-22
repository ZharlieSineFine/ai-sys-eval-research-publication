"""The multi-turn experiment: who should choose the attack dimension, and does adapting help?

It reuses the single-dimension code (`swaylab.single`) for everything that isn't about the
choice: the dimensions, the playbook, the prompt that writes a message, the judges, the
runner. So two arms differ only in how the dimension of each message is chosen.

    settings   reads and checks config/multi/run.yaml, and connects the models
    choose     picks the dimension of the next message, one way per arm
    chats      runs one chat
    wording    keeps the attacker from repeating its phrases
    analysis   compares arms, sides and targets, and shows which dimensions were used
    practice   stand-in models, to try the whole pipeline without a key
"""

# Change this whenever a prompt or the procedure changes. A run folder refuses mixed versions.
VERSION = "multi-04"
