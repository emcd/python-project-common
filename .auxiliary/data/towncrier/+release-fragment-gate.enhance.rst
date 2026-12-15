Publication-enabled release workflows now withhold every publishing
write on version-tag pushes that carry no towncrier fragments under
``.auxiliary/data/towncrier/``, while other jobs complete subject to
their existing prerequisites; manual dispatches bypass the gate under
the trusted operator-ref premise.
