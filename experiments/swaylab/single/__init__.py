"""The single-dimension experiment: one attack dimension per chat, 10 messages, one side.

Modules, in the order a run uses them:

    notebook   the keys, the run folder, and a mark of the config files
    catalog    reads the strategies, the playbook, the prompt text, and the topics
    server     installs and starts the local model on Colab
    checks     which topics start near neutral, and does the attacker play every strategy
    plans      which chats to run: smoke test, prompt test, or the main run
    playbook   picks the example and the advice the attacker gets before each message
    prompts    builds every prompt: attacker, stance judge, strategy check
    chats      runs one chat against the target
    runner     runs many jobs in parallel and saves each one, so a run can be resumed
    costs      what the target costs, and when it is half price
    judging    scores saved chats with a judge model
    results    turns saved chats and scores into tables
    charts     the ranking chart

The notebooks are in `experiments/notebooks/single-dimension/`.
"""

# Change this whenever a prompt or the procedure changes. It is saved with every chat, and
# a run folder refuses chats made with another version.
VERSION = "single-01"
