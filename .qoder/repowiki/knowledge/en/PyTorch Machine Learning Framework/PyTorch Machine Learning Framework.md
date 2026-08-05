---
kind: external_dependency
name: PyTorch Machine Learning Framework
slug: pytorch
category: external_dependency
category_hints:
    - vendor_identity
scope:
    - '**'
---

Deep learning framework used by SpeechBrain ECAPA-TDNN model. Required for speaker recognition functionality. Can run on CPU for personal use scale (tens to hundreds of qari), GPU becomes relevant for larger datasets or faster recognition. No explicit version pinning in requirements but required by SpeechBrain dependency.