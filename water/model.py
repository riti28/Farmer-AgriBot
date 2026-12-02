"""
The deep-learning model of the Water module: an LSTM (Long Short-Term Memory) network.

An LSTM is a recurrent neural network: it reads the 14 days of weather ONE DAY AT A TIME and
keeps a "memory" of what it has seen (hot days, rain showers ...). After the last day its memory
is joined with the crop and crop stage and turned into Low / Medium / High.

    14 days x 8 weather values --> LSTM --> memory (hidden size numbers) --+--> Dense --> 3 classes
    crop + stage (one-hot) -------------------------------------------------+

Training uses PyTorch (only needed for train.py). The trained network is exported to ONNX,
so the app runs it with onnxruntime and does not need PyTorch.
"""
import numpy as np
import torch
from torch import nn


class WaterLSTM(nn.Module):
    def __init__(self, n_day_values, n_static, hidden=32, layers=1):
        super().__init__()
        torch.manual_seed(42)                  # the same starting weights on every run
        self.lstm = nn.LSTM(n_day_values, hidden, num_layers=layers, batch_first=True)
        self.head = nn.Sequential(nn.Linear(hidden + n_static, 32), nn.ReLU(), nn.Linear(32, 3))

    def forward(self, days, static):
        _, (memory, _) = self.lstm(days)            # memory after the last day, one per layer
        return self.head(torch.cat([memory[-1], static], dim=1))   # scores for the 3 classes


def fit(model, days, static, y, epochs=40, seed=42):
    """Train with Adam and cross-entropy loss. 10% of the training rows are kept aside
    (validation) and we keep the weights from the epoch with the lowest validation loss."""
    torch.manual_seed(seed)
    torch.set_num_threads(1)              # one CPU thread: the same result on every run
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(y))
    val, tr = order[: len(y) // 10], order[len(y) // 10:]
    a, b, t = torch.tensor(days), torch.tensor(static), torch.tensor(y)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
    loss_fn = nn.CrossEntropyLoss()
    best_loss, best_state = float("inf"), None
    for epoch in range(epochs):
        model.train()
        for start in range(0, len(tr), 64):                         # mini-batches of 64 rows
            batch = tr[start:start + 64]
            optimizer.zero_grad()
            loss = loss_fn(model(a[batch], b[batch]), t[batch])
            loss.backward()
            optimizer.step()
        rng.shuffle(tr)
        model.eval()
        with torch.no_grad():
            val_loss = loss_fn(model(a[val], b[val]), t[val]).item()
        if val_loss < best_loss:
            best_loss, best_state = val_loss, {k: v.clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)
    return model


def predict_proba(model, days, static):
    model.eval()
    with torch.no_grad():
        return torch.softmax(model(torch.tensor(days), torch.tensor(static)), dim=1).numpy()


def export_onnx(model, days, static, path):
    """Save the trained network as an ONNX file (inputs: days, static; output: scores)."""
    model.eval()
    torch.onnx.export(model, (torch.tensor(days[:1]), torch.tensor(static[:1])), path,
                      input_names=["days", "static"], output_names=["scores"],
                      dynamic_axes={"days": {0: "rows"}, "static": {0: "rows"}, "scores": {0: "rows"}},
                      dynamo=False)
