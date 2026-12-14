"""Exceptions personnalisées de l'application."""


class HearAIException(Exception):
    """Exception de base pour HearAI."""
    pass


class ModelNotLoadedError(HearAIException):
    """Le modèle n'est pas chargé."""
    pass


class AudioProcessingError(HearAIException):
    """Erreur lors du traitement audio."""
    pass


class FileUploadError(HearAIException):
    """Erreur lors de l'upload de fichier."""
    pass


class DatabaseError(HearAIException):
    """Erreur de base de données."""
    pass


class InvalidAudioFormatError(HearAIException):
    """Format audio invalide."""
    pass


class InferenceError(HearAIException):
    """Erreur lors de l'inférence."""
    pass
