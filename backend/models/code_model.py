"""Simple local-first code-model loader + small next-token helper.

This module intentionally avoids calling paid APIs by default. It attempts to
load an on-disk/HF-hosted model (e.g. `Salesforce/codet5-small`). If the
required ML libraries are not available the code falls back to safe heuristics
and returns conservative tokens.
"""
from typing import List
import logging

from backend.config import USE_REMOTE_LLM, MODEL_NAME

try:
    from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSeq2SeqLM
    import torch
except Exception:
    AutoTokenizer = None
    AutoModelForCausalLM = None
    AutoModelForSeq2SeqLM = None
    torch = None

logger = logging.getLogger(__name__)


class CodeModel:
    def __init__(self, model_name: str = MODEL_NAME):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = "cpu"
        self._is_causal = False
        self._cache = {}

        if USE_REMOTE_LLM:
            logger.warning("USE_REMOTE_LLM is enabled - make sure this is intentional")

    def load(self):
        if self.model is not None:
            return True

        if AutoTokenizer is None:
            logger.warning("transformers/torch not available; code-model will use fallbacks")
            return False

        try:
            # Try causal LM first (best for next-token)
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, use_fast=True)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_name)
            self._is_causal = True
        except Exception:
            try:
                # Try seq2seq fallback (some code models are seq2seq)
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, use_fast=True)
                self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
                self._is_causal = False
            except Exception as ex:
                logger.exception("Failed to load model %s: %s", self.model_name, ex)
                self.model = None
                return False

        # move to device if available
        try:
            if torch and torch.cuda.is_available():
                self.device = "cuda"
            else:
                self.device = "cpu"
            if self.model and hasattr(self.model, "to"):
                self.model.to(self.device)
        except Exception:
            logger.exception("Failed to move model to device; continuing on CPU")
            self.device = "cpu"

        return True

    def predict_next_tokens(self, code: str, top_k: int = 5) -> List[str]:
        """Return the top-k candidate next-token strings for the provided code.

        If a model isn't available, return conservative token suggestions.
        """
        key = (code, top_k)
        if key in self._cache:
            return self._cache[key]

        if not self.load() or self.model is None or self.tokenizer is None:
            # fallback heuristic suggestions useful for test generation
            fallback = ["assert", "return", "test_"]
            self._cache[key] = fallback[:top_k]
            return self._cache[key]

        # Only implement next-token extraction for causal LM here
        if self._is_causal:
            try:
                inputs = self.tokenizer(code, return_tensors="pt")
                input_ids = inputs["input_ids"].to(self.device)
                with torch.no_grad():
                    outputs = self.model(input_ids)
                    logits = outputs.logits
                    last_logits = logits[:, -1, :]
                    probs = torch.softmax(last_logits, dim=-1)
                    topk = torch.topk(probs, k=top_k)
                    indices = topk.indices[0].tolist()
                    tokens = [self.tokenizer.decode([i]).strip() for i in indices]
                    self._cache[key] = tokens
                    return tokens
            except Exception:
                logger.exception("Next-token extraction failed; falling back to heuristics")

        # For seq2seq or unexpected models, use conservative fallback
        fallback = ["assert", "return", "test_"]
        self._cache[key] = fallback[:top_k]
        return self._cache[key]


# helper singleton for simple use in MVP
_default_model = None


def get_default_model() -> CodeModel:
    global _default_model
    if _default_model is None:
        _default_model = CodeModel()
    return _default_model
