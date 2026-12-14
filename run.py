from catalogue import generate,build,export
from io_local import render,verify

if __name__ == '__main__':
    generate()
    model=build()
    export(model)
    render(model,dict(name='Tarifs',domain='Catalogue fournisseurs',title='Contrôle avant import',
        accent='#995017',base='#312d28',pale='#fff0d9',
        note='Fournisseurs et tarifs fictifs · Import neutre en euros',
        logo='<path fill="#f3c383" d="M3 4h15l12 12-14 14L3 17Z"/><circle cx="10" cy="11" r="3" fill="#312d28"/>'))
    verify()
