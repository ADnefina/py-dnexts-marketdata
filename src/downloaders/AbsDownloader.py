from abc import ABC, abstractmethod


class AbsDownloader(ABC):

    @abstractmethod
    def start(self):
        pass

    @abstractmethod
    def stop(self):
        pass

    @abstractmethod
    def validate(self):
        pass
