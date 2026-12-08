from importlib.resources import files



def get_example_data(dataset_name):
    """
    This is a smart package loader that locates text files inside our package
    :param dataset_name:
    :return:
    """

    return files(__name__).joinpath(dataset_name).read_text(encoding="utf-8")
