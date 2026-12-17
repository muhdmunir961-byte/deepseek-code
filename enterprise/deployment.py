#!/usr/bin/env python3
"""deployment.py — Kubernetes deployment YAML generator."""


def generate_k8s_manifest(app_name: str = "agentdeep", image: str = "agentdeep:v30", replicas: int = 2, port: int = 8000) -> str:
    return f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: {app_name}
spec:
  replicas: {replicas}
  selector:
    matchLabels:
      app: {app_name}
  template:
    metadata:
      labels:
        app: {app_name}
    spec:
      containers:
        - name: {app_name}
          image: {image}
          ports:
            - containerPort: {port}
"""
