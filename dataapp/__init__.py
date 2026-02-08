"""
DataApp - Aplicação de processamento de dados com arquitetura em camadas.

Este pacote implementa uma arquitetura limpa com separação de responsabilidades:
- Domain: Lógica de negócio pura
- Application: Casos de uso e interfaces
- Infrastructure: Implementações concretas (repositórios, configurações)
- Interface: API FastAPI, CLI e Worker
"""

__version__ = "0.1.0"

