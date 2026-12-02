"""
The deep-learning model of the Soil module: a small TRANSFORMER (the architecture behind LLMs),
used here on a table of numbers ("FT-Transformer" idea).

Every input value (pH, clay, rain ...) becomes a "token" - a short vector of numbers. The crop and
the soil texture become one more token, and a special [CLS] token is added. Self-attention lets
every token look at every other token, so the model can learn combinations such as
"pH 8.2 is fine for cotton but too high for ragi". The [CLS] token is then turned into
Suitable / Moderately suitable / Not suitable.

    11 numbers -> 11 tokens --+
    crop + texture -> 1 token -+--> [CLS] + 12 tokens --> self-attention layer(s) --> [CLS] --> 3 classes

Training uses PyTorch (only needed for train.py). The trained network is exported to ONNX,
so the app runs it with onnxruntime and does not need PyTorch.
"""
import numpy as np
import torch
from torch import nn


class SoilTransformer(nn.Module):
    def __init__(self, n_numbers, n_static, dim=16, heads=2, layers=1):
        super().__init__()
        torch.manual_seed(42)                  # the same starting weights on every run
        self.number_weight = nn.Parameter(torch.randn(n_numbers, dim) * 0.1)   # one vector per input
        self.number_bias = nn.Parameter(torch.zeros(n_numbers, dim))
        self.static_token = nn.Linear(n_static, dim)                           # crop + texture -> 1 token
        self.cls = nn.Parameter(torch.zeros(1, 1, dim))
        layer = nn.TransformerEncoderLayer(dim, heads, dim_feedforward=2 * dim, dropout=0.0, batch_first=True)
        self.encoder = nn.TransformerEncoder(layer, layers, enable_nested_tensor=False)
        self.head = nn.Linear(dim, 3)

    def forward(self, numbers, static):
        tokens = numbers.unsqueeze(2) * self.number_weight + self.number_bias  # (rows, 11, dim)
        tokens = torch.cat([self.cls.expand(numbers.shape[0], -1, -1),
                            self.static_token(static).unsqueeze(1), tokens], dim=1)
        return self.head(self.encoder(tokens)[:, 0])                         # scores for the 3 classes


def fit(model, numbers, static, y, epochs=40, seed=42):
    """Train with Adam and cross-entropy loss. 10% of the training rows are kept aside
    (validation) and we keep the weights from the epoch with the lowest validation loss."""
    torch.manual_seed(seed)
    torch.set_num_threads(1)              # one CPU thread: the same result on every run
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(y))
    val, tr = order[: len(y) // 10], order[len(y) // 10:]
    a, b, t = torch.tensor(numbers), torch.tensor(static), torch.tensor(y)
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


def predict_proba(model, numbers, static):
    model.eval()
    with torch.no_grad():
        return torch.softmax(model(torch.tensor(numbers), torch.tensor(static)), dim=1).numpy()


def export_onnx(model, numbers, static, path):
    """Save the trained network as an ONNX file (inputs: numbers, static; output: scores)."""
    model.eval()
    torch.onnx.export(model, (torch.tensor(numbers[:1]), torch.tensor(static[:1])), path,
                      input_names=["numbers", "static"], output_names=["scores"],
                      dynamic_axes={"numbers": {0: "rows"}, "static": {0: "rows"}, "scores": {0: "rows"}},
                      dynamo=False)
